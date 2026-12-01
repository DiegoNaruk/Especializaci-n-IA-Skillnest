from collections import Counter
 
 
def chequear_balance(ejemplos_raw: list[tuple[str, dict]], clave: str) -> Counter:
	categorias = Counter(salida[clave] for _, salida in ejemplos_raw)
	return categorias
 
 
if __name__ == "__main__":
	from dataset_tuning import ejemplos_raw

	# Cambia "intencion" por la clave que clasifica tus ejemplos
	balance = chequear_balance(ejemplos_raw, "intencion")
	for categoria, cuenta in balance.most_common():
		print(f"{categoria}: {cuenta}")