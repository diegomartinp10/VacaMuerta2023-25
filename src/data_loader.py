from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pandas as pd
import requests
import streamlit as st

from src.config import (
    FILTER_COLUMNS,
    LOCAL_COMPLETION_PATTERNS,
    LOCAL_PRODUCTION_PATTERNS,
    PROJECT_ROOT,
    SETTINGS,
)
from src.data_cleaning import (
    clean_column_names,
    coerce_numeric_columns,
    normalize_dates,
    standardize_operational_schema,
)
from src.data_validation import DataSchemaError, validate_schema


class DataLoaderError(RuntimeError):
    """Base exception for data loading issues."""


def _get_suffix(source: str | Path) -> str:
    if isinstance(source, Path):
        return source.suffix.lower()

    if source.startswith(("http://", "https://")):
        parsed = urlparse(source)
        return Path(parsed.path).suffix.lower()

    return Path(source).suffix.lower()


def _read_csv_from_bytes(payload: bytes) -> pd.DataFrame:
    return pd.read_csv(BytesIO(payload), low_memory=False)


def _read_excel_from_bytes(payload: bytes) -> pd.DataFrame:
    return pd.read_excel(BytesIO(payload), engine="openpyxl")


def _normalize_text(series: pd.Series) -> pd.Series:
    return (
        series.fillna("")
        .astype(str)
        .str.normalize("NFKD")
        .str.encode("ascii", "ignore")
        .str.decode("utf-8")
        .str.upper()
        .str.strip()
    )


def _first_non_null(series: pd.Series):
    valid = series.dropna()
    if valid.empty:
        return None
    return valid.iloc[0]


def _discover_local_public_sources(patterns: list[str]) -> list[Path]:
    matches: list[Path] = []
    for pattern in patterns:
        matches.extend(PROJECT_ROOT.glob(pattern))

    unique_matches = sorted({path.resolve() for path in matches})
    return [Path(path) for path in unique_matches]


def _build_cache_signature() -> tuple[tuple[str, float, int], ...]:
    files: list[Path] = []
    files.extend(_discover_local_public_sources(LOCAL_PRODUCTION_PATTERNS))
    files.extend(_discover_local_public_sources(LOCAL_COMPLETION_PATTERNS))
    if SETTINGS.primary_dataset_path.exists():
        files.append(SETTINGS.primary_dataset_path)

    signature_parts: list[tuple[str, float, int]] = []
    for file_path in sorted({path.resolve() for path in files}):
        stat = file_path.stat()
        signature_parts.append((str(file_path), stat.st_mtime, stat.st_size))

    return tuple(signature_parts)


def _should_rebuild_processed_dataset(
    processed_path: Path,
    production_files: list[Path],
    completion_files: list[Path],
) -> bool:
    if not processed_path.exists():
        return True

    processed_mtime = processed_path.stat().st_mtime
    source_files = production_files + completion_files
    if not source_files:
        return False

    return any(source_file.stat().st_mtime > processed_mtime for source_file in source_files)


def _filter_vaca_muerta_scope(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty:
        return dataframe

    filtered_df = dataframe.copy()
    cuenca_series = _normalize_text(filtered_df["cuenca"]) if "cuenca" in filtered_df.columns else pd.Series(dtype=str)
    resource_series = _normalize_text(filtered_df["tipo_de_recurso"]) if "tipo_de_recurso" in filtered_df.columns else pd.Series(dtype=str)

    scope_mask = cuenca_series.eq("NEUQUINA")
    if "tipo_de_recurso" in filtered_df.columns:
        scope_mask &= resource_series.str.contains("NO CONVENCIONAL", na=False)

    return filtered_df[scope_mask].copy()


def _load_local_production_files(production_files: list[Path]) -> pd.DataFrame:
    production_frames: list[pd.DataFrame] = []
    production_columns = {
        "anio",
        "mes",
        "idpozo",
        "empresa",
        "sigla",
        "cuenca",
        "provincia",
        "tipo_de_recurso",
        "areayacimiento",
        "prod_pet",
        "prod_gas",
    }

    for file_path in production_files:
        for chunk in pd.read_csv(
            file_path,
            usecols=lambda column: column in production_columns,
            chunksize=200_000,
            low_memory=False,
        ):
            chunk = clean_column_names(chunk)
            chunk = standardize_operational_schema(chunk)
            chunk = normalize_dates(chunk)
            chunk = coerce_numeric_columns(chunk)
            chunk = _filter_vaca_muerta_scope(chunk)
            if chunk.empty:
                continue

            available_columns = [
                column
                for column in [
                    "fecha",
                    "idpozo",
                    "sigla",
                    "empresa",
                    "cuenca",
                    "provincia",
                    "tipo_de_recurso",
                    "areayacimiento",
                    "prod_pet",
                    "prod_gas",
                ]
                if column in chunk.columns
            ]
            production_frames.append(chunk[available_columns].copy())

    if not production_frames:
        raise DataLoaderError("No se encontraron registros de produccion para Vaca Muerta en las fuentes locales.")

    return pd.concat(production_frames, ignore_index=True)


def _load_local_completion_file(completion_file: Path) -> pd.DataFrame:
    completion_columns = {
        "idpozo",
        "cuenca",
        "tipo_reservorio",
        "subtipo_reservorio",
        "longitud_rama_horizontal_m",
        "cantidad_fracturas",
        "empresa_informante",
        "yacimiento",
    }

    completion_df = pd.read_csv(
        completion_file,
        usecols=lambda column: column in completion_columns,
        low_memory=False,
    )
    completion_df = clean_column_names(completion_df)
    completion_df = standardize_operational_schema(completion_df)
    completion_df = coerce_numeric_columns(completion_df)

    cuenca_series = _normalize_text(completion_df["cuenca"]) if "cuenca" in completion_df.columns else pd.Series(dtype=str)
    type_series = _normalize_text(completion_df["tipo_reservorio"]) if "tipo_reservorio" in completion_df.columns else pd.Series(dtype=str)
    subtype_series = _normalize_text(completion_df["subtipo_reservorio"]) if "subtipo_reservorio" in completion_df.columns else pd.Series(dtype=str)

    scope_mask = cuenca_series.eq("NEUQUINA") & (
        type_series.str.contains("NO CONVENCIONAL", na=False)
        | subtype_series.str.contains("SHALE|TIGHT", na=False)
    )
    completion_df = completion_df[scope_mask].copy()

    if completion_df.empty:
        return pd.DataFrame(columns=["idpozo", "cantidad_fracturas", "longitud_rama_horizontal_m"])

    aggregated_completion = (
        completion_df.groupby("idpozo", dropna=False)
        .agg(
            cantidad_fracturas=("cantidad_fracturas", "sum"),
            longitud_rama_horizontal_m=("longitud_rama_horizontal_m", "max"),
            empresa_completacion=("empresa", _first_non_null),
            areayacimiento_fractura=("areayacimiento", _first_non_null),
        )
        .reset_index()
    )
    return aggregated_completion


def build_processed_dataset_from_local_public_sources() -> tuple[pd.DataFrame, dict[str, Any]]:
    production_files = _discover_local_public_sources(LOCAL_PRODUCTION_PATTERNS)
    completion_files = _discover_local_public_sources(LOCAL_COMPLETION_PATTERNS)

    if not production_files:
        raise DataLoaderError("No se encontraron archivos locales de produccion para procesar.")

    production_df = _load_local_production_files(production_files)

    if completion_files:
        completion_df = _load_local_completion_file(completion_files[0])
        if not completion_df.empty:
            production_df = production_df.merge(completion_df, on="idpozo", how="left")
            if "empresa_completacion" in production_df.columns:
                production_df["empresa"] = production_df["empresa"].fillna(production_df["empresa_completacion"])
            if "areayacimiento_fractura" in production_df.columns:
                production_df["areayacimiento"] = production_df["areayacimiento"].fillna(production_df["areayacimiento_fractura"])
            production_df = production_df.drop(columns=["empresa_completacion", "areayacimiento_fractura"], errors="ignore")

    production_df = production_df.sort_values(["fecha", "empresa", "sigla"], na_position="last").reset_index(drop=True)

    SETTINGS.primary_dataset_path.parent.mkdir(parents=True, exist_ok=True)
    production_df.to_csv(SETTINGS.primary_dataset_path, index=False)

    metadata = {
        "source": str(SETTINGS.primary_dataset_path),
        "source_name": "dataset procesado generado desde CSV publicos locales",
        "used_fallback": False,
        "rows": len(production_df),
        "columns": len(production_df.columns),
    }
    return production_df, metadata


def download_file(url: str, destination: str | Path, timeout: int = 30) -> Path:
    target_path = Path(destination)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as error:
        raise DataLoaderError(f"No se pudo descargar la fuente remota: {url}") from error

    target_path.write_bytes(response.content)
    return target_path


def load_tabular_source(source: str | Path) -> pd.DataFrame:
    suffix = _get_suffix(source)

    try:
        if isinstance(source, str) and source.startswith(("http://", "https://")):
            response = requests.get(source, timeout=30)
            response.raise_for_status()
            payload = response.content

            if suffix in {".xlsx", ".xls"}:
                return _read_excel_from_bytes(payload)
            if suffix == ".csv":
                return _read_csv_from_bytes(payload)
            raise DataLoaderError(f"Formato remoto no soportado: {suffix or 'sin extension'}")

        source_path = Path(source)
        if not source_path.exists():
            raise DataLoaderError(f"La ruta no existe: {source_path}")

        if suffix == ".csv":
            return pd.read_csv(source_path, low_memory=False)
        if suffix in {".xlsx", ".xls"}:
            return pd.read_excel(source_path, engine="openpyxl")
        raise DataLoaderError(f"Formato local no soportado: {suffix or 'sin extension'}")
    except (OSError, ValueError, requests.RequestException) as error:
        raise DataLoaderError(f"No se pudo leer la fuente tabular: {source}") from error


def prepare_operational_dataset(dataframe: pd.DataFrame) -> pd.DataFrame:
    normalized_df = clean_column_names(dataframe)
    normalized_df = standardize_operational_schema(normalized_df)
    normalized_df = normalize_dates(normalized_df)
    normalized_df = coerce_numeric_columns(normalized_df)

    try:
        validate_schema(normalized_df)
    except DataSchemaError as error:
        raise DataLoaderError(str(error)) from error

    if "fecha" in normalized_df.columns:
        normalized_df = normalized_df[normalized_df["fecha"].notna()].sort_values("fecha")

    return normalized_df.reset_index(drop=True)


def _build_source_candidates() -> list[tuple[str | Path, str, bool]]:
    candidates: list[tuple[str | Path, str, bool]] = []

    if SETTINGS.primary_dataset_path.exists():
        candidates.append((SETTINGS.primary_dataset_path, "dataset procesado local", False))

    if SETTINGS.primary_dataset_url:
        candidates.append((SETTINGS.primary_dataset_url, "dataset remoto configurado", False))

    candidates.append((SETTINGS.fallback_dataset_path, "CSV local de ejemplo", True))
    return candidates


def _load_operational_dataset_uncached() -> tuple[pd.DataFrame, dict[str, Any]]:
    local_production_files = _discover_local_public_sources(LOCAL_PRODUCTION_PATTERNS)
    local_completion_files = _discover_local_public_sources(LOCAL_COMPLETION_PATTERNS)

    if local_production_files and _should_rebuild_processed_dataset(
        SETTINGS.primary_dataset_path,
        local_production_files,
        local_completion_files,
    ):
        try:
            dataset, metadata = build_processed_dataset_from_local_public_sources()
            return prepare_operational_dataset(dataset), metadata
        except DataLoaderError:
            pass

    if SETTINGS.primary_dataset_path.exists():
        dataset = prepare_operational_dataset(load_tabular_source(SETTINGS.primary_dataset_path))
        return dataset, {
            "source": str(SETTINGS.primary_dataset_path),
            "source_name": "dataset procesado local",
            "used_fallback": False,
            "rows": len(dataset),
            "columns": len(dataset.columns),
        }

    if local_production_files:
        try:
            dataset, metadata = build_processed_dataset_from_local_public_sources()
            return prepare_operational_dataset(dataset), metadata
        except DataLoaderError:
            pass

    load_errors: list[str] = []
    for source, source_name, is_fallback in _build_source_candidates():
        try:
            raw_df = load_tabular_source(source)
            dataset = prepare_operational_dataset(raw_df)
            metadata = {
                "source": str(source),
                "source_name": source_name,
                "used_fallback": is_fallback,
                "rows": len(dataset),
                "columns": len(dataset.columns),
            }
            return dataset, metadata
        except DataLoaderError as error:
            load_errors.append(f"{source_name}: {error}")

    raise DataLoaderError(" | ".join(load_errors))


@st.cache_data(show_spinner=False)
def _load_operational_dataset_cached(_cache_signature: tuple[tuple[str, float, int], ...]) -> tuple[pd.DataFrame, dict[str, Any]]:
    return _load_operational_dataset_uncached()


def load_operational_dataset() -> tuple[pd.DataFrame, dict[str, Any]]:
    return _load_operational_dataset_cached(_build_cache_signature())


def get_filter_values(dataframe: pd.DataFrame, column: str) -> list[str]:
    if column not in dataframe.columns:
        return []

    values = dataframe[column].dropna().astype(str).str.strip()
    return sorted(value for value in values.unique().tolist() if value)


def filter_operational_dataset(dataframe: pd.DataFrame, filters: dict[str, Any]) -> pd.DataFrame:
    filtered_df = dataframe.copy()

    for column in FILTER_COLUMNS:
        selected_values = filters.get(column)
        if selected_values is None or column not in filtered_df.columns:
            continue
        if isinstance(selected_values, list) and not selected_values:
            continue
        filtered_df = filtered_df[filtered_df[column].astype(str).isin(selected_values)]

    if "fecha" in filtered_df.columns:
        start_date = filters.get("start_date")
        end_date = filters.get("end_date")
        if start_date:
            filtered_df = filtered_df[filtered_df["fecha"] >= pd.Timestamp(start_date)]
        if end_date:
            inclusive_end = pd.Timestamp(end_date) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
            filtered_df = filtered_df[filtered_df["fecha"] <= inclusive_end]

    return filtered_df.reset_index(drop=True)
