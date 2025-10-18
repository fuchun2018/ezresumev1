from pathlib import Path


class ResumeSelector:
    def __init__(self, filename: str = "resume.pdf"):
        self.filename = filename

    def get_resume(self) -> str:

        relative_data_path = Path("data") / self.filename

        script_location = Path(__file__).resolve()
        project_root = (script_location.parent.parent.parent.parent).resolve()

        full_file_path = project_root / relative_data_path

        return str(full_file_path)