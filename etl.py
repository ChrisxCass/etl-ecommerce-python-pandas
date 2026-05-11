import pandas as pd
import glob
import os


archivos = glob.glob('data/ecommerce_*.csv')
if not archivos:
    print("No se encontraron los archivos. Asegurate de descargarlos en la carpeta data/")
    print("Deberías tener: ecommerce_orders.csv, ecommerce_customers.csv, etc.")
else:
    print(f"Archivos encontrados: {len(archivos)}")
    for f in sorted(archivos):
        print(f"  - {os.path.basename(f)}")

# Cargamos los Dataframes necesarios
df_customers = pd.read_csv('./data/ecommerce_customers.csv')
df_products = pd.read_csv('./data/ecommerce_products.csv')
df_orders = pd.read_csv('./data/ecommerce_orders.csv')
df_order_items = pd.read_csv('./data/ecommerce_order_items.csv')

# # Visualizamos columnas y tipos de datos
df_orders.info()

# # Validamos cantidad de nulos por columna antes de hacer cambios
total_nulls = df_orders.isna().sum()
print(f"Nulos totales: {total_nulls}")

# Reemplazamos nulos en columnas que los tengan
df_orders_clean = df_orders.fillna({'promotion_id': 0, 'status': 'cancelado','subtotal': float(0), 'discount_percent': float(0), 'notes': ''})

# Eliminamos las ordenes que no tienen customer_id, total_amount o payment_method (nulls)
df_orders_clean = df_orders_clean.dropna(subset=['payment_method'])
df_orders_clean = df_orders_clean.dropna(subset=['customer_id'])
df_orders_clean = df_orders_clean.dropna(subset=['total_amount'])

# # Validamos cantidad de nulos por columna despues de hacer cambios
new_total_nulls_df_orders = df_orders_clean.isna().sum()
print(new_total_nulls_df_orders)

# # Contamos las registros que habian antes y luego de eliminar los nulos
print(f"*Filas antes: {len(df_orders)} - Filas despues: {len(df_orders_clean)}")

# # Contar elementos duplicados por order_id
print(f"Elementos Duplicados: {df_orders_clean.duplicated(subset=['order_id']).sum()}")

# # Mostrar los duplicados
print(df_orders_clean[df_orders_clean.duplicated()])

# Eliminamos los duplicados
df_orders_clean = df_orders_clean.drop_duplicates(subset=['order_id'], keep='last')

# # Validamos que ya no existen duplicados
print(f"Elementos Duplicados: {df_orders_clean.sort_values('order_date').duplicated(subset=['order_id']).sum()}")

# Convertimos a fecha la columna 'order_date'
df_orders_clean['order_date'] = pd.to_datetime(df_orders_clean['order_date'], format='%Y-%m-%d', errors="coerce")

# Aseguramos que la columna subtotal y total sea numerico
df_orders_clean['subtotal'] = pd.to_numeric(df_orders_clean['subtotal'], errors="coerce")
df_orders_clean['total_amount'] = pd.to_numeric(df_orders_clean['total_amount'], errors="coerce")

# Convertirmos a text la columna 'notes'
df_orders_clean['notes'] = df_orders_clean['notes'].astype("string")

# Verificamos los cambios
print(df_orders_clean.dtypes)

print("***1. ¿Cuáles son los 5 clientes que más gastaron?***")

# Unimos los df orders y customers para obtener el nombre del cliente que mas gasto
df_merged_customer_orders = pd.merge(df_orders_clean[['customer_id','total_amount']], df_customers[['customer_id','first_name','last_name']], on='customer_id')

# Unimos first y last name
df_merged_customer_orders["full_name"] = (
    df_merged_customer_orders["first_name"] + " " +
    df_merged_customer_orders["last_name"]
)

# Agrupamos a los clientes por el el monto total gastado
sum_customer_spend = df_merged_customer_orders.groupby(['customer_id']).agg({
    'full_name': "first",
    'total_amount': 'sum'
    }).reset_index()

# Obtenemos la fila con el customer que mas gasto (PRUEBA)
# maximum_customer_spend = sum_customer_spend.loc[[sum_customer_spend['total_amount'].idxmax()]]

# Obtenemos los 5 clientes que mas gastaron
five_maximum_customer_spend = sum_customer_spend.sort_values('total_amount',ascending=False).head(5)

print(five_maximum_customer_spend)

print("***2. ¿Cuál es el producto más vendido (por cantidad)?***")

# Contabilizar solo productos entregados
df_delivered_products = df_orders_clean.loc[
    df_orders_clean["status"] == "entregado",
    ["order_id"]
]

# Mergeamos los DF para obtener los datos relacionados que necesitamos
df_merged_order_products = df_delivered_products.merge(
    df_order_items[['order_id', 'quantity', 'product_id']],
    on='order_id'
    ).merge(
        df_products[['product_id', 'product_name']],
        on="product_id"
        )

# Agrupamos los productos vendidos por cantidad
# best_selling_products = df_merged_order_products.groupby('product_name').agg({
#         'quantity': 'sum'
#     }).reset_index()

# Extraer el producto mas vendido
# best_selling_product = best_selling_products.loc[[best_selling_products['quantity'].idxmax()]]

best_product = (
    df_merged_order_products
    .groupby("product_name", as_index=False)["quantity"]
    # .groupby("product_name")["quantity"]
    .sum()
    # .idxmax()
    .sort_values("quantity", ascending=False)
    .head(1)
)

# Obtener el producto con mayor cantidad con IDXMAX

# totals = (
#     df_merged_order_products
#     .groupby("product_name")["quantity"]
#     .sum()
# )

# best_name = totals.idxmax()
# best_quantity = totals.loc[best_name]

# result = {
#     "product_name": totals.idxmax(),
#     "quantity": totals.max()
# }

# print(result)


# print(best_selling_product)
print(best_product)

print("***3. ¿Cómo evolucionaron las ventas mes a mes?***")

# Extraer el mes de las ventas y año
df_orders_clean['month'] = df_orders_clean['order_date'].dt.month
df_orders_clean['year'] = df_orders_clean['order_date'].dt.year

# Agrupar año y mes
orders_per_month = df_orders_clean.groupby(['year','month']).agg({
    'total_amount': 'sum',
}).reset_index()

# Version Mejorada:
orders_per_month_V2 = (
    df_orders_clean
    .groupby(df_orders_clean["order_date"].dt.to_period("M"))["total_amount"]
    .sum()
    .round(2)
    .reset_index()
)
# Cambiar nombre de columnas (Aplicando tip, nombre mas descriptivos, otro caso usar RENAME) 
orders_per_month_V2.columns = ['mes', 'total_ventas']

# print(orders_per_month)
print(orders_per_month_V2)


print("******************************************************************")

print(df_orders_clean.head(n=5))
# df_orders_clean.info()

# LOAD - Guardá en CSV
orders_per_month_V2.to_csv('output/ventas-por-mes.csv', index=False)

print("Archivo ventas por mes guardado en formato CSV")

# LOAD - Guardá en PARQUET
orders_per_month_V2.to_parquet('output/ventas-por-mes.parquet', index=False)

print("Archivo ventas por mes guardado en formato parquet")


# TABLAS COMPLETAS orders_clean
# LOAD - Guardá en CSV
df_orders_clean.to_csv('output/orders_clean.csv', index=False)

print("Archivo orders_clean guardado en formato CSV")

# LOAD - Guardá en PARQUET
df_orders_clean.to_parquet('output/orders_clean.parquet', index=False) # compression="gzip"

print("Archivo orders_clean guardado en formato parquet")

# Comparar tamaños
csv_size = os.path.getsize('output/orders_clean.csv') / 1024
parquet_size = os.path.getsize('output/orders_clean.parquet') / 1024

print(f"Tamaño CSV: {csv_size:.1f} KB")
print(f"Tamaño Parquet: {parquet_size:.1f} KB")
print(f"Parquet es {csv_size/parquet_size:.1f}x más chico")
