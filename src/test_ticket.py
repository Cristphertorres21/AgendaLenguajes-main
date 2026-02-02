import unittest
# Intentamos importar la lógica (que aún no hemos separado, por eso fallará al inicio)
from validaciones import validar_datos_ticket 

class TestValidacionTicket(unittest.TestCase):

    # Prueba 1: Un ticket válido debe pasar
    def test_ticket_valido(self):
        resultado, mensaje = validar_datos_ticket("Falla Wifi", "No conecta", "Incidencia", "Alta")
        self.assertTrue(resultado) # Esperamos True
        self.assertEqual(mensaje, "OK")

    # Prueba 2: Título vacío debe fallar
    def test_titulo_vacio(self):
        resultado, mensaje = validar_datos_ticket("", "No conecta", "Incidencia", "Alta")
        self.assertFalse(resultado) # Esperamos False
        self.assertEqual(mensaje, "Asunto y descripción del ticket son obligatorios.")

    # Prueba 3: Título demasiado largo debe fallar
    def test_titulo_muy_largo(self):
        titulo_largo = "A" * 101 # 101 caracteres (el límite es 100)
        resultado, mensaje = validar_datos_ticket(titulo_largo, "Desc", "Incidencia", "Alta")
        self.assertFalse(resultado)
        self.assertIn("no puede tener más de 100 caracteres", mensaje)

if __name__ == '__main__':
    unittest.main()