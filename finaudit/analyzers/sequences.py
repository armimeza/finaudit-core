import pandas as pd

class SequenceAnalyzer:
    def __init__(self, dataframe: pd.DataFrame, sequence_column: str):
        self.df = dataframe
        self.col = sequence_column

    def find_gaps(self):
        """Localiza rupturas o vacíos en la numeración secuencial correlativa."""
        seq_series = pd.to_numeric(self.df[self.col], errors='coerce').dropna().astype(int)
        if seq_series.empty:
            return {"total_gaps": 0, "detected_gaps": []}
            
        seq_sorted = seq_series.unique()
        seq_sorted.sort()
        
        full_range = set(range(seq_sorted[0], seq_sorted[-1] + 1))
        actual_set = set(seq_sorted)
        missing_numbers = sorted(list(full_range - actual_set))
        
        return {
            "total_gaps": len(missing_numbers),
            "detected_gaps": missing_numbers[:50]
        }

    def find_duplicates(self):
        """Rastrea documentos duplicados en la secuencia de auditoría."""
        duplicates = self.df[self.df.duplicated(subset=[self.col], keep=False)]
        summary = duplicates.groupby(self.col).size().reset_index(name='repeticiones')
        return {
            "total_duplicates": len(summary),
            "duplicate_details": summary.to_dict(orient='records')
        }
