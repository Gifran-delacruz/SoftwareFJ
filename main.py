
from abc import ABC, abstractmethod
import logging

# Registro de eventos y errores
logging.basicConfig(
    filename="sistema.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# EXCEPCIONES PERSONALIZADAS
class DatosInvalidosError(Exception):
    pass


class ServicioNoDisponibleError(Exception):
    pass


class ReservaError(Exception):
    pass


class ClienteNoEncontradoError(Exception):
    pass


# CLASE ABSTRACTA
class Entidad(ABC):
    def __init__(self, codigo):
        if not isinstance(codigo, str) or not codigo.strip():
            raise DatosInvalidosError("El codigo no puede estar vacio.")
        self.codigo = codigo.strip()

    @abstractmethod
    def mostrar_informacion(self):
        pass


# CLASE CLIENTE
class Cliente(Entidad):
    def __init__(self, codigo, nombre, correo, telefono):
        super().__init__(codigo)

        if not isinstance(nombre, str) or not nombre.strip():
            raise DatosInvalidosError("El nombre no puede estar vacio.")

        if not isinstance(correo, str) or "@" not in correo or "." not in correo:
            raise DatosInvalidosError("El correo no es valido.")

        if not isinstance(telefono, str) or not telefono.isdigit() or len(telefono) < 7:
            raise DatosInvalidosError("El telefono debe tener minimo 7 digitos.")

        self.__nombre = nombre.strip()
        self.__correo = correo.strip()
        self.__telefono = telefono.strip()

    @property
    def nombre(self):
        return self.__nombre

    def mostrar_informacion(self):
        return f"Cliente: {self.__nombre} - {self.__correo}"


# CLASE ABSTRACTA SERVICIO
class Servicio(Entidad, ABC):
    def __init__(self, codigo, nombre, precio):
        super().__init__(codigo)

        if not isinstance(nombre, str) or not nombre.strip():
            raise DatosInvalidosError("El nombre del servicio es obligatorio.")

        try:
            precio = float(precio)
        except (TypeError, ValueError) as error:
            raise DatosInvalidosError("El precio debe ser numerico.") from error

        if precio <= 0:
            raise DatosInvalidosError("El precio debe ser mayor que cero.")

        self.nombre = nombre.strip()
        self.precio = precio

    def validar_parametros(self, duracion, descuento, impuesto):
        if isinstance(duracion, bool) or not isinstance(duracion, (int, float)) or duracion <= 0:
            raise DatosInvalidosError("La duracion debe ser mayor que cero.")

        if isinstance(descuento, bool) or not isinstance(descuento, (int, float)):
            raise DatosInvalidosError("El descuento debe ser numerico.")

        if descuento < 0 or descuento > 100:
            raise DatosInvalidosError("El descuento debe estar entre 0 y 100.")

        if isinstance(impuesto, bool) or not isinstance(impuesto, (int, float)):
            raise DatosInvalidosError("El impuesto debe ser numerico.")

        if impuesto < 0:
            raise DatosInvalidosError("El impuesto no puede ser negativo.")

    @abstractmethod
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        pass

    @abstractmethod
    def describir_servicio(self):
        pass

    def mostrar_informacion(self):
        return f"{self.nombre}: ${self.precio}"


# SERVICIO 1: RESERVA DE SALA
class ReservaSala(Servicio):
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        self.validar_parametros(duracion, descuento, impuesto)

        subtotal = self.precio * duracion
        subtotal -= subtotal * descuento / 100
        total = subtotal + subtotal * impuesto / 100

        return round(total, 2)

    def describir_servicio(self):
        return "Reserva de sala por horas."


# SERVICIO 2: ALQUILER DE EQUIPOS
class AlquilerEquipo(Servicio):
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        self.validar_parametros(duracion, descuento, impuesto)

        subtotal = (self.precio * duracion) + 5000
        subtotal -= subtotal * descuento / 100
        total = subtotal + subtotal * impuesto / 100

        return round(total, 2)

    def describir_servicio(self):
        return "Alquiler de equipos con cargo fijo de preparacion de $5000."


# SERVICIO 3: ASESORIA
class Asesoria(Servicio):
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        self.validar_parametros(duracion, descuento, impuesto)

        subtotal = (self.precio * duracion) + 10000
        subtotal -= subtotal * descuento / 100
        total = subtotal + subtotal * impuesto / 100

        return round(total, 2)

    def describir_servicio(self):
        return "Servicio de asesoria con cargo de preparacion de $10000."


# CLASE RESERVA
class Reserva(Entidad):
    def __init__(self, codigo, cliente, servicio, duracion):
        super().__init__(codigo)

        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError("El cliente no es valido.")

        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError("El servicio no es valido.")

        servicio.validar_parametros(duracion, 0, 0)

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.estado = "Pendiente"

    def confirmar(self):
        if self.estado != "Pendiente":
            raise ReservaError("Solo se pueden confirmar reservas pendientes.")

        self.estado = "Confirmada"
        logging.info("Reserva %s confirmada.", self.codigo)

    def cancelar(self):
        if self.estado in ("Cancelada", "Procesada"):
            raise ReservaError("No se puede cancelar esta reserva.")

        self.estado = "Cancelada"
        logging.info("Reserva %s cancelada.", self.codigo)

    def procesar(self, descuento=0, impuesto=0):
        try:
            if self.estado != "Confirmada":
                raise ReservaError("La reserva debe estar confirmada.")

            total = self.servicio.calcular_costo(
                self.duracion, descuento, impuesto
            )

            self.estado = "Procesada"
            logging.info("Reserva %s procesada.", self.codigo)
            return total

        except ReservaError:
            logging.error("Error al procesar la reserva %s.", self.codigo)
            raise

        except Exception as error:
            logging.exception("Error inesperado al procesar la reserva.")
            raise ReservaError("No fue posible procesar la reserva.") from error

        finally:
            logging.info("Finalizo el intento de procesamiento de %s.", self.codigo)

    def mostrar_informacion(self):
        return (
            f"Reserva: {self.codigo} - "
            f"Cliente: {self.cliente.nombre} - "
            f"Servicio: {self.servicio.nombre} - "
            f"Estado: {self.estado}"
        )


# SISTEMA PRINCIPAL
class SistemaSoftwareFJ:
    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, cliente):
        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError("El objeto no es un cliente valido.")

        if any(c.codigo == cliente.codigo for c in self.clientes):
            raise DatosInvalidosError("El codigo del cliente ya existe.")

        self.clientes.append(cliente)
        logging.info("Cliente %s registrado.", cliente.codigo)

    def registrar_servicio(self, servicio):
        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError("El objeto no es un servicio valido.")

        if any(s.codigo == servicio.codigo for s in self.servicios):
            raise DatosInvalidosError("El codigo del servicio ya existe.")

        self.servicios.append(servicio)
        logging.info("Servicio %s registrado.", servicio.codigo)

    def crear_reserva(self, codigo, codigo_cliente, codigo_servicio, duracion):
        cliente = next(
            (c for c in self.clientes if c.codigo == codigo_cliente), None
        )

        servicio = next(
            (s for s in self.servicios if s.codigo == codigo_servicio), None
        )

        if cliente is None:
            raise ClienteNoEncontradoError("No se encontro el cliente.")

        if servicio is None:
            raise ServicioNoDisponibleError("No se encontro el servicio solicitado.")

        if any(r.codigo == codigo for r in self.reservas):
            raise ReservaError("El codigo de reserva ya existe.")

        reserva = Reserva(codigo, cliente, servicio, duracion)
        self.reservas.append(reserva)

        logging.info("Reserva %s creada.", codigo)
        return reserva


# PRUEBAS DEL SISTEMA
def ejecutar_pruebas():
    sistema = SistemaSoftwareFJ()

    print("====================================")
    print(" SISTEMA DE GESTION SOFTWARE FJ")
    print("====================================")

    # 1. Registro correcto de cliente
    print("\nOPERACION 1: Registrar cliente")
    try:
        cliente = Cliente("C001", "Maria Lopez", "maria@gmail.com", "3001234567")
        sistema.registrar_cliente(cliente)
    except Exception as error:
        print("Error:", error)
    else:
        print("Cliente registrado correctamente.")

    # 2. Registro incorrecto de cliente
    print("\nOPERACION 2: Registrar cliente con datos incorrectos")
    try:
        cliente_malo = Cliente("C002", "", "correo", "123")
        sistema.registrar_cliente(cliente_malo)
    except DatosInvalidosError as error:
        print("Error controlado:", error)
        logging.error("Error en registro de cliente: %s", error)

    # 3. Crear servicio de sala
    print("\nOPERACION 3: Crear servicio de sala")
    sala = ReservaSala("S001", "Reserva de sala", 50000)
    sistema.registrar_servicio(sala)
    print("Servicio de sala creado correctamente.")

    # 4. Crear servicio de equipos
    print("\nOPERACION 4: Crear servicio de alquiler de equipos")
    equipo = AlquilerEquipo("S002", "Alquiler de equipos", 30000)
    sistema.registrar_servicio(equipo)
    print("Servicio de equipo creado correctamente.")

    # 5. Crear servicio de asesoria
    print("\nOPERACION 5: Crear servicio de asesoria")
    asesoria = Asesoria("S003", "Asesoria", 70000)
    sistema.registrar_servicio(asesoria)
    print("Servicio de asesoria creado correctamente.")

    # 6. Crear servicio con precio incorrecto
    print("\nOPERACION 6: Crear servicio con precio incorrecto")
    try:
        servicio_malo = ReservaSala("S004", "Sala", -1000)
        sistema.registrar_servicio(servicio_malo)
    except DatosInvalidosError as error:
        print("Error controlado:", error)
        logging.error("Error al crear servicio: %s", error)

    # 7. Crear reserva correctamente
    print("\nOPERACION 7: Crear reserva")
    reserva = sistema.crear_reserva("R001", "C001", "S001", 2)
    print("Reserva creada correctamente.")

    # 8. Crear reserva con cliente inexistente
    print("\nOPERACION 8: Reserva con cliente inexistente")
    try:
        sistema.crear_reserva("R002", "C999", "S001", 2)
    except ClienteNoEncontradoError as error:
        print("Error controlado:", error)
        logging.error("Error al crear reserva: %s", error)

    # 9. Confirmar reserva
    print("\nOPERACION 9: Confirmar reserva")
    try:
        reserva.confirmar()
        print("Reserva confirmada correctamente.")
    except ReservaError as error:
        print("Error:", error)

    # 10. Procesar reserva
    print("\nOPERACION 10: Procesar reserva")
    try:
        total = reserva.procesar()
        print("Reserva procesada correctamente.")
        print("Total a pagar:", total, "pesos")
    except ReservaError as error:
        print("Error:", error)

    # 11. Intentar cancelar reserva procesada
    print("\nOPERACION 11: Cancelar reserva procesada")
    try:
        reserva.cancelar()
    except ReservaError as error:
        print("Error controlado:", error)
        logging.error("Error al cancelar reserva: %s", error)

    # 12. Calcular costo de equipo con descuento e impuesto
    print("\nOPERACION 12: Calcular costo con descuento e impuesto")
    try:
        costo = equipo.calcular_costo(3, 10, 19)
        print("Costo final del alquiler:", costo, "pesos")
    except DatosInvalidosError as error:
        print("Error:", error)

    # 13. Calcular costo con descuento incorrecto
    print("\nOPERACION 13: Calcular costo con descuento incorrecto")
    try:
        equipo.calcular_costo(2, 150, 19)
    except DatosInvalidosError as error:
        print("Error controlado:", error)
        logging.error("Error en calculo: %s", error)

    # 14. Crear reserva con duracion incorrecta
    print("\nOPERACION 14: Crear reserva con duracion incorrecta")
    try:
        sistema.crear_reserva("R003", "C001", "S001", -2)
    except DatosInvalidosError as error:
        print("Error controlado:", error)
        logging.error("Error en duracion: %s", error)

    # 15. Intentar reservar un servicio inexistente
    print("\nOPERACION 15: Reservar servicio inexistente")
    try:
        sistema.crear_reserva("R004", "C001", "S999", 1)
    except ServicioNoDisponibleError as error:
        print("Error controlado:", error)
        logging.error("Servicio no disponible: %s", error)

    # 16. Mostrar informacion de los servicios
    print("\nOPERACION 16: Mostrar servicios")
    for servicio in sistema.servicios:
        print(servicio.describir_servicio())
        print("Costo de una unidad:", servicio.calcular_costo())

    print("\nEl sistema termino las pruebas.")
    print("Los eventos y errores se guardaron en sistema.log.")


if __name__ == "__main__":
    try:
        ejecutar_pruebas()
    except Exception as error:
        logging.critical("Error general del sistema: %s", error, exc_info=True)
        print("Ocurrio un error inesperado:", error)
    finally:
        print("Programa finalizado.")
