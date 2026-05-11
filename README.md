readme_content = """
# Mi Primer ETL con Python

## Descripción
Pipeline ETL que procesa datos de e-commerce para generar métricas de ventas. (HANDS-ON) primeros pasos.

## Cómo correr
```bash
pip install pandas pyarrow
python etl.py
```

## Decisiones de limpieza
- **Nulos**: Eliminé filas sin customer_id, total_amount y payment_method
- **Duplicados**: Eliminé duplicados por order_id, quedándome con el más reciente
- **Tipos**: Convertí order_date a datetime, subtotal y total_amount a numérico

## Output
- `ventas_por_mes.csv`: Ventas totales por mes
- `orders_clean.parquet`: Dataset limpio en formato optimizado

## Autor
Christian Casafranca - 11-05-2026
"""

with open('README.md', 'w') as f:
    f.write(readme_content)

print("README.md creado")