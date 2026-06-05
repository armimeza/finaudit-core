import pandas as pd
from finaudit.core.normalizer import DataNormalizer

class FinancialEngine:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.df = None

    def load_and_sanitize(self, date_col: str, amount_col: str, id_col: str):
        """Carga el archivo y ejecuta el saneamiento automatizado."""
        try:
            if self.file_path.endswith('.csv'):
                self.df = pd.read_csv(self.file_path)
            elif self.file_path.endswith(('.xls', '.xlsx')):
                self.df = pd.read_excel(self.file_path)
            else:
                return False, "Formato no soportado. Use CSV o Excel (.xlsx)."
        except Exception as e:
            return False, f"Error al abrir archivo: {str(e)}"

        if self.df is dict or self.df is None:
            return False, "Estructura de datos inválida."

        required = [date_col, amount_col, id_col]
        missing = [c for c in required if c not in self.df.columns]
        if missing:
            return False, f"Columnas requeridas ausentes: {missing}"

        # Sanitizar datos críticos financieros
        self.df[amount_col] = self.df[amount_col].apply(DataNormalizer.clean_currency)
        self.df = DataNormalizer.normalize_dates(self.df, date_col)
        self.df = self.df.dropna(subset=[id_col, amount_col])
        
        return True, "Saneamiento e indexación completados."
