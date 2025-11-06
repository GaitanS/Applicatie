"""Service for managing drafts and auto-save functionality"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..models.work_instruction import WorkInstruction, GeneralInfo, Step


class DraftService:
    """Service for saving and loading draft work instructions"""

    def __init__(self, drafts_dir: str = "drafts"):
        self.drafts_dir = Path(drafts_dir)
        self.drafts_dir.mkdir(parents=True, exist_ok=True)
        self.autosave_file = self.drafts_dir / "autosave.json"

    def save_draft(self, work_instruction: WorkInstruction, is_autosave: bool = False) -> bool:
        """
        Save work instruction as draft

        Args:
            work_instruction: The work instruction to save
            is_autosave: If True, saves as autosave.json, else creates timestamped file

        Returns:
            True if saved successfully
        """
        try:
            data = self._serialize(work_instruction)

            if is_autosave:
                filepath = self.autosave_file
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filepath = self.drafts_dir / f"draft_{timestamp}.json"

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            print(f"Error saving draft: {e}")
            return False

    def load_autosave(self) -> Optional[WorkInstruction]:
        """Load the autosaved draft if it exists"""
        if not self.autosave_file.exists():
            return None

        try:
            with open(self.autosave_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return self._deserialize(data)
        except Exception as e:
            print(f"Error loading autosave: {e}")
            return None

    def clear_autosave(self) -> bool:
        """Delete the autosave file"""
        try:
            if self.autosave_file.exists():
                os.remove(self.autosave_file)
            return True
        except Exception as e:
            print(f"Error clearing autosave: {e}")
            return False

    def has_autosave(self) -> bool:
        """Check if autosave file exists"""
        return self.autosave_file.exists()

    def get_autosave_time(self) -> Optional[datetime]:
        """Get the modification time of autosave file"""
        if not self.autosave_file.exists():
            return None
        timestamp = os.path.getmtime(self.autosave_file)
        return datetime.fromtimestamp(timestamp)

    def _serialize(self, wi: WorkInstruction) -> dict:
        """Convert WorkInstruction to JSON-serializable dict"""
        return {
            'general_info': {
                'product_reference': wi.general_info.product_reference,
                'equipment_number': wi.general_info.equipment_number,
                'operation': wi.general_info.operation,
                'client': wi.general_info.client,
                'denumire': wi.general_info.denumire,
                'revizie_data': wi.general_info.revizie_data,
            },
            'steps': [
                {
                    'number': step.number,
                    'description': step.description,
                    'key_points': step.key_points,
                    'image_path': step.image_path,
                    'notes': step.notes,
                    'effect': step.effect,
                }
                for step in wi.steps
            ],
            'created_at': wi.created_at.isoformat(),
            'version': wi.version,
        }

    def _deserialize(self, data: dict) -> WorkInstruction:
        """Convert dict back to WorkInstruction"""
        wi = WorkInstruction()

        # Load general info
        gi_data = data.get('general_info', {})
        wi.general_info = GeneralInfo(
            product_reference=gi_data.get('product_reference', ''),
            equipment_number=gi_data.get('equipment_number', ''),
            operation=gi_data.get('operation', ''),
            client=gi_data.get('client', ''),
            denumire=gi_data.get('denumire', ''),
            revizie_data=gi_data.get('revizie_data', ''),
        )

        # Load steps
        wi.steps = [
            Step(
                number=step_data['number'],
                description=step_data.get('description', ''),
                key_points=step_data.get('key_points', ''),
                image_path=step_data.get('image_path'),
                notes=step_data.get('notes', ''),
                effect=step_data.get('effect', ''),
            )
            for step_data in data.get('steps', [])
        ]

        # Load metadata
        if 'created_at' in data:
            wi.created_at = datetime.fromisoformat(data['created_at'])
        wi.version = data.get('version', '1.0')

        return wi
