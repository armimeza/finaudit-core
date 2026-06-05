import argparse
import json
from tabulate import tabulate
from finaudit.core.engine import FinancialEngine
from finaudit.analyzers.sequences import SequenceAnalyzer
from finaudit.analyzers.benford import BenfordAnalyzer

def main():
    parser = argparse.ArgumentParser(description="FinAudit-Core CLI")
    parser.add_argument('--input', required=True, help="Ruta del archivo CSV/Excel")
    parser.add_argument('--date_col', required=True, help="Columna de Fechas")
    parser.add_argument('--amount_col', required=True, help="Columna de Montos")
    parser.add_argument('--id_col', required=True, help="Columna de Factura/Secuencia")
    parser.add_argument('--json_output', help="Ruta de exportación JSON")

    args = parser.parse_args()

    print("\n" + "="*60)
    print(" INICIANDO EJECUCIÓN FORENSE CONTABLE - FINAUDIT-CORE")
    print("="*60)

    engine = FinancialEngine(args.input)
    success, message = engine.load_and_sanitize(args.date_col, args.amount_col, args.id_col)
    
    if not success:
        print(f"❌ Error Operacional: {message}")
        return

    print(f"✅ {message}")
    print(f"📊 Dataset limpio listo para análisis. Total filas: {len(engine.df)}\n")

    # Ejecución Secuencial
    seq_analyzer = SequenceAnalyzer(engine.df, args.id_col)
    gaps = seq_analyzer.find_gaps()
    dups = seq_analyzer.find_duplicates()

    print("-" * 50)
    print("🔍 INFORME DE INTEGRIDAD SECUENCIAL (AUDITORÍA)")
    print("-" * 50)
    print(f"• Brechas secuenciales halladas: {gaps['total_gaps']}")
    if gaps['total_gaps'] > 0:
        print(f"  Muestra de folios ausentes: {gaps['detected_gaps'][:10]}")
    print(f"• Registros con ID Duplicado: {dups['total_duplicates']}\n")

    # Ejecución Estadística Benford
    benford_analyzer = BenfordAnalyzer(engine.df, args.amount_col)
    benford = benford_analyzer.run_test()

    print("-" * 50)
    print("🧮 RESULTADOS DISTRIBUCIÓN MATEMÁTICA DE BENFORD")
    print("-" * 50)
    print(f"• Estado: {benford['status']}")
    
    if "distribucion" in benford and benford["distribucion"]:
        table_data = []
        for digito, metrics in benford["distribucion"].items():
            table_data.append([
                digito, 
                f"{metrics['observado_pct']}%", 
                f"{metrics['teorico_pct']}%", 
                f"{metrics['desviacion_abs']}%", 
                metrics['estado']
            ])
        
        print(tabulate(table_data, headers=["Dígito", "Obs %", "Teo %", "Desv %", "Estado"], tablefmt="grid"))
        
        if benford.get('alerta_anomalia'):
            print("\n⚠️ ADVERTENCIA: Se han detectado discrepancias estadísticas severas en los dígitos de los montos. Patrón típico de manipulación de registros.")
        else:
            print("\n✨ Parámetros estables: La distribución numérica cumple el comportamiento transaccional esperado.")

    if args.json_output:
        report = {"gaps": gaps, "duplicates": dups, "benford": benford}
        with open(args.json_output, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=4, ensure_ascii=False)
        print(f"\n💾 Archivo de auditoría generado en: {args.json_output}")

if __name__ == "__main__":
    main()
