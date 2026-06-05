import pandas as pd
import re

class DataNormalizer:
    @staticmethod
    def clean_currency(value):
        """Elimina símbolos de moneda, espacios y normaliza separadores decimales."""
        if pd.isna(value):
            return 0.0
        if isinstance(value, (int, float)):
            return float(value)
        
        val_str = str(value).strip()
        # Eliminar símbolos comunes de monedas ($ , € , C$)
        val_str = re.sub(r'[\$\€\£\|C\$]', '', val_str)
        val_str = val_str.replace(" ", "")
        
        if not val_str:
            return 0.0
        
        # Saneamiento de comas de millares y puntos decimales
        if ',' in val_str and '.' in val_str:
            if val_str.find(',') < val_str.find('.'):
                val_str = val_str.replace(',', '')  # Estilo Americano: 1,234.56
            else:
                val_str = val_str.replace('.', '').replace(',', '.')  # Estilo Europeo: 1.234,56
        elif ',' in val_str and '.' not in val_str:
            if len(val_str.split(',')[1]) == 2:
                val_str = val_str.replace(',', '.')
            else:
                val_str = val_str.replace(',', '')
                
        try:
            return float(val_str)
        except ValueError:
            return 0.0

    @staticmethod
    def normalize_dates(df, date_column):
        """Convierte una columna de fechas a un formato homologado YYYY-MM-DD."""
        df = df.copy()
        if date_column in df.columns:
            df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
        return df
