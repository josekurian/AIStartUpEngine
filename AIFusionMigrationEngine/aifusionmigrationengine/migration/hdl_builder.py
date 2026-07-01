"""HDL (HCM Data Loader) file builder.

Generates .dat files in Oracle's HCM Data Loader format for migrating
HR data from EBS HRMS or PeopleSoft HCM to Oracle Fusion HCM.

Reference: Oracle HCM Data Loader Developer Guide (24C+)
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
import csv
import io


class HDLObject(str, Enum):
    """Supported HDL business objects."""
    # Person & Employment
    WORKER                = "Worker"
    PERSON_NAME           = "PersonName"
    PERSON_ADDRESS        = "PersonAddress"
    PERSON_EMAIL          = "PersonEmail"
    PERSON_PHONE          = "PersonPhone"
    EMPLOYMENT_TERMS      = "EmploymentTerms"
    WORK_RELATIONSHIP     = "WorkRelationship"
    ASSIGNMENT            = "Assignment"
    ASSIGNMENT_SUPERVISOR = "AssignmentSupervisor"
    # Organization
    LOCATION              = "Location"
    DEPARTMENT            = "Department"
    JOB                   = "Job"
    GRADE                 = "Grade"
    POSITION              = "Position"
    # Compensation
    SALARY                = "Salary"
    COMPENSATION_OBJECT   = "CompensationObject"
    # Payroll
    PAYROLL               = "Payroll"
    PAYROLL_ELEMENT       = "ElementEntry"
    BANK_ACCOUNT          = "PersonBankAccount"
    # Benefits
    BENEFIT_PLAN          = "BenefitPlan"
    PLAN_ENROLLMENT       = "Enrollment"
    # Absence
    ABSENCE_PLAN          = "AbsencePlan"
    ABSENCE_ENTRY         = "AbsenceEntry"
    # Time & Labor
    TIME_CARD             = "TimeCard"


# Required fields per HDL object (simplified — actual schemas have more)
HDL_REQUIRED_FIELDS: dict[HDLObject, list[str]] = {
    HDLObject.WORKER: [
        "METADATA", "PersonNumber", "StartDate", "DateOfBirth",
        "CategoryCode", "EffectiveStartDate", "EffectiveEndDate",
    ],
    HDLObject.ASSIGNMENT: [
        "METADATA", "EffectiveStartDate", "EffectiveEndDate",
        "PersonNumber", "AssignmentNumber", "AssignmentType",
        "BusinessUnitShortCode", "LegalEntityName",
        "DepartmentName", "JobCode", "GradeCode", "LocationCode",
        "WorkerType", "PrimaryAssignmentFlag",
    ],
    HDLObject.SALARY: [
        "METADATA", "DateFrom", "DateTo",
        "AssignmentNumber", "SalaryBasisName",
        "SalaryAmount", "CurrencyCode",
    ],
    HDLObject.PERSON_NAME: [
        "METADATA", "PersonNumber", "EffectiveStartDate",
        "LegislationCode", "LastName", "FirstName",
    ],
    HDLObject.PERSON_ADDRESS: [
        "METADATA", "PersonNumber", "DateFrom",
        "AddressType", "CountryCode", "AddressLine1", "TownOrCity",
    ],
    HDLObject.LOCATION: [
        "METADATA", "EffectiveStartDate", "SetCode",
        "LocationCode", "LocationName", "CountryCode",
    ],
    HDLObject.DEPARTMENT: [
        "METADATA", "EffectiveStartDate",
        "DepartmentName", "OrganizationUsageCode", "StatusCode",
    ],
    HDLObject.PAYROLL_ELEMENT: [
        "METADATA", "ElementName", "AssignmentNumber",
        "EffectiveStartDate", "EffectiveEndDate",
    ],
}


@dataclass
class HDLRecord:
    """A single HDL data record."""
    object_type: HDLObject
    fields: dict[str, Any]
    operation: str = "MERGE"  # MERGE | CREATE | UPDATE | DELETE

    def to_dat_rows(self) -> list[str]:
        """Convert to HDL .dat format rows."""
        # METADATA row: defines field order
        field_names = list(self.fields.keys())
        metadata_row = f"METADATA|{self.object_type.value}|" + "|".join(field_names)
        # DATA row
        data_values = [str(v) if v is not None else "" for v in self.fields.values()]
        data_row = f"{self.operation}|{self.object_type.value}|" + "|".join(data_values)
        return [metadata_row, data_row]


@dataclass
class HDLFile:
    """Represents a complete HDL .dat file."""
    filename: str
    objects: list[HDLRecord] = field(default_factory=list)

    def add_record(self, record: HDLRecord) -> None:
        self.objects.append(record)

    def to_dat_content(self) -> str:
        """Render the .dat file content."""
        lines: list[str] = []
        current_metadata: str | None = None

        for record in self.objects:
            field_names = list(record.fields.keys())
            metadata_row = (
                f"METADATA|{record.object_type.value}|" + "|".join(field_names)
            )
            # Only emit METADATA row when it changes
            if metadata_row != current_metadata:
                lines.append(metadata_row)
                current_metadata = metadata_row

            data_values = [
                str(v) if v is not None else "" for v in record.fields.values()
            ]
            lines.append(
                f"{record.operation}|{record.object_type.value}|"
                + "|".join(data_values)
            )

        return "\n".join(lines) + "\n"

    def validate(self) -> list[str]:
        """Basic validation — checks required fields are present."""
        errors: list[str] = []
        for i, record in enumerate(self.objects):
            required = HDL_REQUIRED_FIELDS.get(record.object_type, [])
            for req_field in required:
                if req_field not in ("METADATA", record.operation) and req_field not in record.fields:
                    errors.append(
                        f"Record {i} ({record.object_type.value}): missing required field '{req_field}'"
                    )
        return errors


class HDLBuilder:
    """Builds HDL .dat files from migrated HR data.

    Usage:
        builder = HDLBuilder()
        builder.add_worker(person_number="EMP001", ...)
        dat_content = builder.build("workers.dat")
    """

    def __init__(self) -> None:
        self._records: list[HDLRecord] = []

    def add_worker(
        self,
        person_number: str,
        start_date: str,
        date_of_birth: str,
        category_code: str = "EMP",
        effective_start: str = "1900/01/01",
        effective_end: str = "4712/12/31",
        **extra: Any,
    ) -> "HDLBuilder":
        fields = {
            "PersonNumber": person_number,
            "StartDate": start_date,
            "DateOfBirth": date_of_birth,
            "CategoryCode": category_code,
            "EffectiveStartDate": effective_start,
            "EffectiveEndDate": effective_end,
            **extra,
        }
        self._records.append(HDLRecord(HDLObject.WORKER, fields))
        return self

    def add_assignment(
        self,
        person_number: str,
        assignment_number: str,
        business_unit: str,
        department_name: str,
        job_code: str,
        effective_start: str,
        effective_end: str = "4712/12/31",
        **extra: Any,
    ) -> "HDLBuilder":
        fields = {
            "PersonNumber": person_number,
            "AssignmentNumber": assignment_number,
            "AssignmentType": "E",
            "BusinessUnitShortCode": business_unit,
            "DepartmentName": department_name,
            "JobCode": job_code,
            "EffectiveStartDate": effective_start,
            "EffectiveEndDate": effective_end,
            "WorkerType": "E",
            "PrimaryAssignmentFlag": "Y",
            **extra,
        }
        self._records.append(HDLRecord(HDLObject.ASSIGNMENT, fields))
        return self

    def add_salary(
        self,
        assignment_number: str,
        salary_basis: str,
        amount: float,
        currency: str,
        date_from: str,
        date_to: str = "4712/12/31",
    ) -> "HDLBuilder":
        fields = {
            "AssignmentNumber": assignment_number,
            "SalaryBasisName": salary_basis,
            "SalaryAmount": str(amount),
            "CurrencyCode": currency,
            "DateFrom": date_from,
            "DateTo": date_to,
        }
        self._records.append(HDLRecord(HDLObject.SALARY, fields))
        return self

    def build(self, filename: str = "migration.dat") -> HDLFile:
        hdl_file = HDLFile(filename=filename, objects=self._records.copy())
        self._records = []
        return hdl_file

    def record_count(self) -> int:
        return len(self._records)
