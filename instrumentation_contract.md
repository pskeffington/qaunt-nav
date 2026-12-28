# Python-Rust instrumentation contract (version 0.2.0)

Status: architecture only. No hardware-dependent code is implemented in v0.2.0. The Python package validates the records defined here and is the reference for their semantics. The Rust acquisition, signal-processing, calibration and storage crates are scheduled for M04.

## 1. Record types

Two record types are defined. Their JSON Schemas are in architecture/schemas/ and their Python validators are in models/quantum_sensing/records.py.

- measurement-v1: one sample or one block of samples, UTF-8 JSON Lines.
- calibration-v1: one calibration event, UTF-8 JSON, append-only.

Both carry a schema_version string. Additive fields bump the minor version; any removal or change of meaning bumps the major version. Readers reject unknown major versions.

## 2. Time

- time_utc: ISO 8601 with a trailing Z and up to nine fractional digits.
- time_source: GNSS_PPS when the timestamp is disciplined by a pulse-per-second reference, LOCAL_MONOTONIC otherwise. Records tagged LOCAL_MONOTONIC must not be fused with magnetic data without an alignment record.
- Monotonic counters are stored separately and never used as UTC.

## 3. Values and units

- field_t: a number for total-field records (field_kind "total") or a three-element array for vector records (field_kind "vector").
- Values are in tesla. The unit field names the display unit (T, nT or pT) and is used for presentation only; storage is always in tesla.
- No implicit unit conversion is performed at read time.

## 4. Uncertainty metadata

- standard_uncertainty_t: standard uncertainty (1 sigma) in tesla, non-negative.
- uncertainty_distribution: normal, uniform, rectangular or t. Uniform bounds convert to standard uncertainty by dividing by the square root of three (JCGM 100:2008).
- coverage_factor: positive number; 1.0 for standard uncertainty.

## 5. Status codes

OK, DEAD_ZONE, DROPOUT, SATURATED, UNSYNCHRONIZED. Dead-zone and dropout samples are recorded, not silently removed.

## 6. Provenance and traceability

- config_sha256: SHA-256 of the canonical JSON of the simulation or acquisition configuration (sorted keys, compact separators, ASCII).
- calibration_id: refers to a calibration-v1 record that was valid at time_utc.
- calibration-v1 carries procedure_id, reference_instrument, valid_from_utc, valid_to_utc, residual_std_t and parameters.
- Raw logs are append-only. Each file has a SHA-256 entry in an index that is written at close. Processing is done by versioned scripts that never modify raw files.

## 7. Error taxonomy (Rust side)

- AcquisitionError: device absent, timeout, checksum failure.
- CalibrationExpired: no calibration record covers time_utc.
- TimeUnsynchronized: no PPS lock within the configured limit.
- Dead-zone, dropout and saturation are status values, not errors.

## 8. Rust trait sketch (not implemented)

```rust
pub enum SampleStatus { Ok, DeadZone, Dropout, Saturated, Unsynchronized }

pub struct RawSample {
    pub monotonic_ns: u64,
    pub counts: i64,
    pub status: SampleStatus,
}

pub trait MagnetometerSource {
    fn architecture(&self) -> &'static str;
    fn read_block(&mut self, max_samples: usize) -> Result<Vec<RawSample>, AcquisitionError>;
}
```

## 9. Test obligations

- Python validator tests reject missing keys, negative uncertainties, unknown statuses and malformed timestamps (tests/test_architecture_and_navigation.py).
- Golden records (to be added with the first hardware) must round-trip through the validator.
- A Rust release must produce records that pass the Python validator unchanged.

## 10. Out of scope for v0.2.0

Device drivers, real-time scheduling guarantees, network transport and encryption.
