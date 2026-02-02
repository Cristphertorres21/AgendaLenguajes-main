# src/models.py
class Ticket:
    MAX_TITULO = 100
    MAX_DESC = 500
    STATUS_DEFAULT = 'En espera'
    INITIAL_COMPLETED = 0
    INITIAL_PENDING = 0

    def __init__(self, titulo, descripcion, tipo, prioridad):
        self.titulo = titulo 
        self.descripcion = descripcion
        self.tipo = tipo
        self.prioridad = prioridad

    @property
    def titulo(self):
        return self._titulo

    @titulo.setter
    def titulo(self, value):
        if not value: raise ValueError("El asunto es obligatorio.")
        self._titulo = value.strip()

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, value):
        if not value: raise ValueError("La descripción es obligatoria.")
        self._descripcion = value.strip()


    def _es_titulo_invalido(self):
        return len(self.titulo) > self.MAX_TITULO

    def _es_descripcion_invalida(self):
        return len(self.descripcion) > self.MAX_DESC

    def validar(self):
        # Ahora el código se lee como prosa
        if self._es_titulo_invalido():
            raise ValueError(f"El asunto excede los {self.MAX_TITULO} caracteres.")

        if self._es_descripcion_invalida():
            raise ValueError(f"La descripción excede los {self.MAX_DESC} caracteres.")

        if not self.tipo:
            raise ValueError("Debes seleccionar el tipo de ticket.")

        if not self.prioridad:
            raise ValueError("Debes seleccionar la prioridad.")
            
        return True