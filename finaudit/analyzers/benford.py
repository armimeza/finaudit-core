import numpy as np
import pandas as pd

class BenfordAnalyzer:
    def __init__(self, dataframe: pd.DataFrame, amount_column: str):
        self.df = dataframe
        self.col = amount_column

    def run_test(self):
        """Aplica la Ley de Benford sobre el primer dígito significativo."""
        amounts = self.df[self.df[self.col] > 0][self.col]
        if amounts.empty:
            return {"status": "Muestra sin valores mayores a cero.", "distribucion": {}}
            
        first_digits = amounts.astype(str).str.replace(r'^[0\.\s\-]+', '', regex=True).str[0]
        first_digits = pd.to_numeric(first_digits, errors='coerce')
        first_digits = first_digits[first_digits.between(1, 9)]
        
        total_counts = len(first_digits)
        if total_counts < 50:
            return {"status": "Muestra insuficiente (<50 registros válidos).", "distribucion": {}}
            
        observed_counts = first_digits.value_counts().reindex(range(1, 10), fill_value=0)
        observed_pct = (observed_counts / total_counts).to_dict()
        benford_dist = {d: np.log10(1 + 1/d) for d in range(1, 10)}
        
        comparison = {}
        anomaly_detected = False
        
        for d in range(1, 10):
            obs = observed_pct[d]
            theo = benford_dist[d]
            diff = abs(obs - theo)
            alert = "⚠️ Desviación" if diff > 0.06 else "OK"
            if diff > 0.06:
                anomaly_detected = True
                
            comparison[d] = {
                "observado_pct": round(obs * 100, 2),
                "teorico_pct": round(theo * 100, 2),
                "desviacion_abs": round(diff * 100, 2),
                "estado": alert
            }
            
        return {
            "status": "Análisis completado con éxito.",
            "alerta_anomalia": anomaly_detected,
            "total_registros_analizados": total_counts,
            "distribucion": comparison
        }
