"""Data models for Work Instruction - Pydantic version for FastAPI"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class GeneralInfo(BaseModel):
    """General information about the work instruction"""
    product_reference: str = ""
    equipment_number: str = ""
    operation: str = ""
    client: str = ""
    denumire: str = ""
    revizie_data: str = ""

    model_config = {
        "json_schema_extra": {
            "example": {
                "product_reference": "90156-727/xxxx",
                "equipment_number": "1097279",
                "operation": "OP60.2",
                "client": "Volkswagen",
                "denumire": "Asamblarea finala",
                "revizie_data": "00/22.10.2025"
            }
        }
    }


class Step(BaseModel):
    """A single step in the work instruction"""
    number: int
    description: str = ""  # PAȘII PRINCIPALI (CE FACEM?)
    key_points: str = ""   # PUNCTE CHEIE (CUM FACEM?)
    effect: str = ""       # EFECTUL NECONFORMITĂȚII
    image_path: Optional[str] = None
    annotations_json: Optional[str] = None  # NEW: Fabric.js annotations as JSON string
    notes: str = ""

    def has_image(self) -> bool:
        """Check if step has an image"""
        return self.image_path is not None and self.image_path != ""

    model_config = {
        "json_schema_extra": {
            "example": {
                "number": 1,
                "description": "Preluare carcasa jos",
                "key_points": "Se ia o carcasa din cutia din partea dreapta a statiei",
                "effect": "Urmatorul proces este afectat",
                "image_path": "/uploads/session123/step_1.jpg",
                "annotations_json": None,
                "notes": ""
            }
        }
    }


class WorkInstruction(BaseModel):
    """Complete work instruction with general info and steps"""
    general_info: GeneralInfo = Field(default_factory=GeneralInfo)
    steps: List[Step] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    version: str = "2.0.0"

    def add_step(self) -> Step:
        """Add a new step and return it"""
        step = Step(number=len(self.steps) + 1, effect="Urmatorul proces este afectat")
        self.steps.append(step)
        return step

    def remove_step(self, index: int) -> None:
        """Remove a step and renumber remaining steps"""
        if 0 <= index < len(self.steps):
            self.steps.pop(index)
            self._renumber_steps()

    def move_step(self, from_index: int, to_index: int) -> None:
        """Move a step from one position to another"""
        if 0 <= from_index < len(self.steps) and 0 <= to_index < len(self.steps):
            step = self.steps.pop(from_index)
            self.steps.insert(to_index, step)
            self._renumber_steps()

    def _renumber_steps(self) -> None:
        """Renumber all steps sequentially"""
        for i, step in enumerate(self.steps, start=1):
            step.number = i

    def is_valid(self) -> tuple[bool, List[str]]:
        """Validate the work instruction and return errors"""
        errors = []

        # Validate general info
        if not self.general_info.product_reference.strip():
            errors.append("Referință produs este obligatorie")
        if not self.general_info.equipment_number.strip():
            errors.append("Număr echipament este obligatoriu")
        if not self.general_info.operation.strip():
            errors.append("Operație este obligatorie")

        # Validate steps
        if len(self.steps) == 0:
            errors.append("Cel puțin un pas este obligatoriu")

        for i, step in enumerate(self.steps, start=1):
            if not step.description.strip():
                errors.append(f"Pasul {i}: Descrierea este obligatorie")

        return len(errors) == 0, errors

    model_config = {
        "json_schema_extra": {
            "example": {
                "general_info": {
                    "product_reference": "90156-727/xxxx",
                    "equipment_number": "1097279",
                    "operation": "OP60.2"
                },
                "steps": [
                    {
                        "number": 1,
                        "description": "Preluare carcasa",
                        "key_points": "Se ia o carcasa din cutie",
                        "effect": "Urmatorul proces este afectat"
                    }
                ],
                "created_at": "2024-10-31T10:00:00",
                "version": "2.0.0"
            }
        }
    }
