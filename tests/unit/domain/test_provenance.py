from datetime import UTC, datetime

import pytest

from neuro_ephys.domain.provenance import Provenance

VALID_HASH = "a" * 64


def make_provenance(**overrides):
    """Build a valid Provenance. Tests override only the field they care about."""
    data = {
        "input_sha256": VALID_HASH,
        "sorter_name": "example-sorter",
        "sorter_version": "1.0.0",
        "parameters": {"detect_threshold": 5.5},
        "created_at": datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
    }
    data.update(overrides)
    return Provenance(**data)


# A valid record exposes all its fields
def test_exposes_all_fields():
    provenance = make_provenance()

    assert provenance.input_sha256 == VALID_HASH
    assert provenance.sorter_name == "example-sorter"
    assert provenance.sorter_version == "1.0.0"
    assert provenance.parameters == {"detect_threshold": 5.5}
    assert provenance.created_at == datetime(2026, 12, 1, 10, 0, tzinfo=UTC)


# Checks that created_at is a datetime
def test_rejects_non_datetime_created_at():
    with pytest.raises(
        ValueError, match="created_at must be a timezone-aware datetime"
    ):
        make_provenance(created_at="2026-12-01T10:00:00Z")  # Not a datetime object


# Checks that a datetime without timezone information is rejected
def test_rejects_naive_datetime():
    naive_dt = datetime(2026, 12, 1, 10, 0)  # No timezone info
    with pytest.raises(
        ValueError, match="created_at must be a timezone-aware datetime"
    ):
        make_provenance(created_at=naive_dt)


# Checks hash is a string
def test_rejects_non_string_sha256():
    with pytest.raises(
        ValueError,
        match="input_sha256 must be a str and a valid SHA256 hash in lowercase hexadecimal",
    ):
        make_provenance(input_sha256=12345)  # Not a string


# Checks hash is a valid SHA256 hash
@pytest.mark.parametrize(
    "bad_hash",
    [
        "a" * 63,  # too short
        "a" * 65,  # too long
        "g" * 64,  # not hexadecimal
        "A" * 64,  # uppercase
        "a" * 64 + "\n",  # newline
        "",  # empty
    ],
)
def test_rejects_invalid_sha256(bad_hash):
    with pytest.raises(
        ValueError,
        match="input_sha256 must be a str and a valid SHA256 hash in lowercase hexadecimal",
    ):
        make_provenance(input_sha256=bad_hash)


# Checks empty sorter name is rejected
def test_rejects_empty_sorter_name():
    with pytest.raises(ValueError, match="sorter_name must be a non-empty string"):
        make_provenance(sorter_name="")


# Checks that sorter name is a string
def test_sorter_name_is_string():
    with pytest.raises(ValueError, match="sorter_name must be a non-empty string"):
        make_provenance(sorter_name=123)


# Checks empty version is rejected
def test_rejects_empty_sorter_version():
    with pytest.raises(ValueError, match="sorter_version must be a non-empty string"):
        make_provenance(sorter_version="")


# Checks sorter version is a string
def test_sorter_version_is_string():
    with pytest.raises(ValueError, match="sorter_version must be a non-empty string"):
        make_provenance(sorter_version=123)


# Checks that parameters are copied at creation, so that later changes to the original dict don't affect the record (the assigned dict can still be edited though)
def test_copies_parameters_at_creation():
    original_params = {"detect_threshold": 5.5}
    provenance = make_provenance(parameters=original_params)

    # Modify the original dict
    original_params["detect_threshold"] = 6.0

    # Ensure the provenance record is unchanged
    assert provenance.parameters == {"detect_threshold": 5.5}


# Checks that parameters are read-only
def test_parameters_are_read_only():
    provenance = make_provenance()
    with pytest.raises(TypeError):
        provenance.parameters["detect_threshold"] = 6.0


# Checks that nested parameters are copied at creation
def test_copies_nested_parameters():
    original_params = {"filter": {"low": 300}}
    provenance = make_provenance(parameters=original_params)

    # Modify the original dict
    original_params["filter"]["low"] = 400

    # Ensure the provenance record is unchanged
    assert provenance.parameters == {"filter": {"low": 300}}


# Checks that inner dicts values are read-only
# The implementation must freeze nested dicts too. Lists inside parameters are out of scope for now.
def test_nested_parameters_are_read_only():
    provenance = make_provenance(parameters={"filter": {"low": 300}})
    with pytest.raises(TypeError):
        provenance.parameters["filter"]["low"] = 400


# Checks that unequal data gives unequal records
def test_unequal_data_gives_unequal_records():
    provenance1 = make_provenance()
    provenance2 = make_provenance(sorter_name="different-sorter")

    assert provenance1 != provenance2


# Checks that fields can't be assigned after creation
@pytest.mark.parametrize(
    "field_name, new_value",
    [
        ("input_sha256", "b" * 64),
        ("sorter_name", "new-sorter"),
        ("sorter_version", "2.0.0"),
        ("parameters", {"detect_threshold": 6.0}),
        ("created_at", datetime(2026, 12, 1, 11, 0, tzinfo=UTC)),
    ],
)
def test_fields_are_immutable(field_name, new_value):
    provenance = make_provenance()
    with pytest.raises(AttributeError):
        setattr(provenance, field_name, new_value)


# Checks that equal data gives equal records
def test_equality_of_records():
    provenance1 = make_provenance()
    provenance2 = make_provenance()

    assert provenance1 == provenance2
    # assert hash(provenance1) == hash(provenance2) --> not in spec as for now


# Checks that nested equal parameters give equal records
def test_equality_of_records_with_nested_parameters():
    provenance1 = make_provenance(parameters={"filter": {"low": 300}})
    provenance2 = make_provenance(parameters={"filter": {"low": 300}})

    assert provenance1 == provenance2
