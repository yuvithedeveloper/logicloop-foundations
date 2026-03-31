from pydantic import BaseModel


class ProjectStepSubmitRequest(BaseModel):
    answer_payload: dict


class ProjectFinalSubmitRequest(BaseModel):
    answer_payload: dict
