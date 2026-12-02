
from pydantic import BaseModel, HttpUrl, Field, ValidationError, field_validator, model_validator  # noqa: F401  # type: ignore[reportMissingImports]


class JobPosting(BaseModel):
    title: str
    company: str
    url: HttpUrl
    salary_lpa: float | None = Field(default=None, ge=0)
    remote: bool = False
    location: str | None = None

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        #The " " means join using exactly one space.split convert it into list and then join it back to string with one space between them. 
        value = " ".join(value.split())
        if not value:
            raise ValueError("title can't be empty")
        return value

    @model_validator(mode="after")
    def require_onsite_location(self):
        if not self.remote and not self.location:
            raise ValueError("location is required for on-site jobs")
        return self


def parse_postings(raw: list[dict]) -> tuple[list[JobPosting], list[str]]:
   
    valid_postings: list[JobPosting] = []
    errors: list[str] = []
    for index, record in enumerate(raw):
        try:
            valid_postings.append(JobPosting.model_validate(record))
        except ValidationError as exc:
            first_error = exc.errors()[0]
            field = str(first_error["loc"][0]) if first_error["loc"] else "posting"
            errors.append(f"record {index}: {field}: {first_error['msg']}")
    return valid_postings, errors