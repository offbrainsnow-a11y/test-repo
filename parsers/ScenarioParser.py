import os
import re


class ScenarioParser:
    """
    Читає файл сценарію і перетворює його на "сирий" текст.
    Підтримує .txt та .docx.
    """

    def read(self, filepath: str) -> str:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Scenario file not found: {filepath}")

        ext = os.path.splitext(filepath)[1].lower()

        if ext == '.txt':
            return self._read_txt(filepath)
        elif ext == '.docx':
            return self._read_docx(filepath)
        elif ext == '.pdf':
            raise NotImplementedError("PDF parsing requires 'pypdf' or similar integration.")
        else:
            raise ValueError(f"Unsupported file format: {ext}")

    def _read_txt(self, filepath: str) -> str:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            return f.read()

    def _read_docx(self, filepath: str) -> str:
        try:
            from docx import Document
        except ImportError:
            raise ImportError("Please install python-docx library: pip install python-docx")

        doc = Document(filepath)
        full_text = []
        for para in doc.paragraphs:
            # Зберігаємо відступи, бо вони важливі для сценаріїв,
            # але тут просто беремо текст для подальшої обробки AI
            if para.text.strip():
                full_text.append(para.text)

        return "\n".join(full_text)