import hashlib
import json
import re

ALLOWED_UNITS = {"T", "nT", "pT", "Hz", "rad", "deg", "s", "m", "K"}
ALLOWED_STATUS = {"OK", "DEAD_ZONE", "DROPOUT", "SATURATED", "UNSYNCHRONIZED"}
ALLOWED_TIME_SOURCES = {"GNSS_PPS", "LOCAL_MONOTONIC"}
ALLOWED_DISTRIBUTIONS = {"normal", "uniform", "rectangular", "t"}
UTC_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,9})?Z$")

MEASUREMENT_REQUIRED = (
    "schema_version",
    "record_id",
    "sensor_id",
    "architecture",
    "time_utc",
    "time_source",
    "field_kind",
    "field_t",
    "unit",
    "standard_uncertainty_t",
    "uncertainty_distribution",
    "coverage_factor",
    "status",
    "calibration_id",
    "config_sha256",
)

CALIBRATION_REQUIRED = (
    "schema_version",
    "calibration_id",
    "sensor_id",
    "architecture",
    "procedure_id",
    "reference_instrument",
    "valid_from_utc",
    "valid_to_utc",
    "residual_std_t",
    "parameters",
    "config_sha256",
)


def config_fingerprint(payload):
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def validate_measurement(record):
    errors = [f"missing:{key}" for key in MEASUREMENT_REQUIRED if key not in record]
    if errors:
        return errors
    if record["schema_version"] != "measurement-v1":
        errors.append("schema_version")
    if record["unit"] not in ALLOWED_UNITS or record["unit"] not in {"T", "nT", "pT"}:
        errors.append("unit")
    if not UTC_PATTERN.match(str(record["time_utc"])):
        errors.append("time_utc")
    if record["time_source"] not in ALLOWED_TIME_SOURCES:
        errors.append("time_source")
    if record["status"] not in ALLOWED_STATUS:
        errors.append("status")
    if record["uncertainty_distribution"] not in ALLOWED_DISTRIBUTIONS:
        errors.append("uncertainty_distribution")
    if record["field_kind"] == "total":
        if not isinstance(record["field_t"], (int, float)):
            errors.append("field_t_type")
    elif record["field_kind"] == "vector":
        values = record["field_t"]
        if not (isinstance(values, list) and len(values) == 3 and all(isinstance(v, (int, float)) for v in values)):
            errors.append("field_t_vector")
    else:
        errors.append("field_kind")
    if not isinstance(record["standard_uncertainty_t"], (int, float)) or record["standard_uncertainty_t"] < 0:
        errors.append("standard_uncertainty_t")
    if not isinstance(record["coverage_factor"], (int, float)) or record["coverage_factor"] <= 0:
        errors.append("coverage_factor")
    return errors


def validate_calibration(record):
    errors = [f"missing:{key}" for key in CALIBRATION_REQUIRED if key not in record]
    if errors:
        return errors
    if record["schema_version"] != "calibration-v1":
        errors.append("schema_version")
    if not (UTC_PATTERN.match(str(record["valid_from_utc"])) and UTC_PATTERN.match(str(record["valid_to_utc"]))):
        errors.append("valid_interval_format")
    elif record["valid_from_utc"] >= record["valid_to_utc"]:
        errors.append("valid_interval_order")
    if not isinstance(record["residual_std_t"], (int, float)) or record["residual_std_t"] < 0:
        errors.append("residual_std_t")
    if not isinstance(record["parameters"], dict):
        errors.append("parameters")
    return errors
