# Constantes extraídas de tu código original
MAX_TITULO = 100
MAX_DESC = 500

def validar_datos_ticket(titulo, desc, tipo, prioridad):
    # 1. Validar campos vacíos
    if not titulo or not desc:
        return False, "Asunto y descripción del ticket son obligatorios."
    
    # 2. Validar longitud título
    if len(titulo) > MAX_TITULO:
        return False, f"El asunto no puede tener más de {MAX_TITULO} caracteres."

    # 3. Validar longitud descripción
    if len(desc) > MAX_DESC:
        return False, f"La descripción no puede tener más de {MAX_DESC} caracteres."

    # 4. Validar selectores
    if not tipo:
        return False, "Debes seleccionar el tipo de ticket (Problema, Incidencia o Solicitud)."

    if not prioridad:
        return False, "Debes seleccionar la prioridad (Baja, Media o Alta)."

    # Si todo pasa:
    return True, "OK"