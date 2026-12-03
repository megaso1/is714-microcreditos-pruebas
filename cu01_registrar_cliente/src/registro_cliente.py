"""CU01 Registrar cliente (App de microcréditos). Construido para hacer pasar tests/ sin modificarlos."""
import hashlib, hmac, json, re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from cryptography.fernet import Fernet


class TiempoAgotado(Exception): pass
class ServicioNoDisponible(Exception): pass
class AutorizacionRequerida(Exception): pass
class AccesoDenegado(Exception): pass


def solo_digitos(documento: str) -> str:
    return re.sub(r"\D", "", documento)


class Cliente:
    """Experto en información: conoce sus datos (diccionario de clases, Tabla 39)."""
    def __init__(self, numeroDocumento, nombre, celular, correo, ingresoMensual,
                 fechaAutorizacion, estado="Registrado"):
        if fechaAutorizacion is None:                       # RF14, RNF02
            raise AutorizacionRequerida("Sin autorización no se registra")
        self.numeroDocumento = solo_digitos(numeroDocumento)
        self.nombre, self.celular, self.correo = nombre, celular, correo
        self.ingresoMensual, self.fechaAutorizacion, self.estado = ingresoMensual, fechaAutorizacion, estado


class ValidadorDatos:
    LIMITE_FOTO_KB = 300                                    # RNF08

    @staticmethod
    def fotoValida(tamanoKB) -> bool:
        return 0 < tamanoKB <= ValidadorDatos.LIMITE_FOTO_KB


class ValidadorIdentidad:
    """Aísla al proveedor externo de KYC (RF01): Bajo acoplamiento."""
    def __init__(self, proveedor): self.proveedor = proveedor
    def validar(self, documento, nombre) -> bool:
        return bool(self.proveedor.validar(solo_digitos(documento), nombre))


class ConsultorListas:
    """Aísla al proveedor externo de listas restrictivas (RF04). Falla segura."""
    def __init__(self, proveedor): self.proveedor = proveedor
    def consultar(self, documento) -> str:
        try:
            aparece = self.proveedor.consultar(solo_digitos(documento))
        except (TiempoAgotado, ServicioNoDisponible):
            return "SIN_RESPUESTA"                          # nunca se asume "limpio"
        return "COINCIDENCIA" if aparece else "LIMPIO"


@dataclass
class Veredicto:
    estado: str
    identidad_valida: bool
    resultado_listas: Optional[str]
    motivo: Optional[str]


class VerificacionCliente:
    """Interfaz del componente de verificación: verificar(documento, nombre)."""
    def __init__(self, identidad: ValidadorIdentidad, listas: ConsultorListas):
        self.identidad, self.listas = identidad, listas

    def verificar(self, documento, nombre) -> Veredicto:
        if not self.identidad.validar(documento, nombre):                       # decisión 1
            return Veredicto("Rechazado por identidad", False, None, "Identidad no validada")
        resultado = self.listas.consultar(documento)
        if resultado == "SIN_RESPUESTA":                                        # decisión 2
            return Veredicto("Pendiente de revisión manual", True, resultado,
                             "Servicio de listas sin respuesta")
        if resultado == "COINCIDENCIA":                                         # decisión 3
            return Veredicto("Rechazado por listas", True, resultado,
                             "Coincidencia en listas restrictivas")
        return Veredicto("Verificado", True, resultado, None)


class RegistroClientes:
    """Alta cohesión: solo persiste y consulta clientes. RNF07: cifrado, acceso por rol y registro."""
    ROLES_COMPLETOS = {"cumplimiento", "riesgo"}

    def __init__(self):
        self._f = Fernet(Fernet.generate_key())
        self._llave_indice = Fernet.generate_key()
        self._almacen, self.accesos = {}, []

    def _indice(self, documento):
        return hmac.new(self._llave_indice, solo_digitos(documento).encode(), hashlib.sha256).hexdigest()

    def _cifrar(self, valor): return self._f.encrypt(str(valor).encode()).decode()
    def _descifrar(self, valor): return self._f.decrypt(valor.encode()).decode()

    def guardar(self, c: Cliente):
        self._almacen[self._indice(c.numeroDocumento)] = {
            "documento": self._cifrar(c.numeroDocumento), "ingresoMensual": self._cifrar(c.ingresoMensual),
            "nombre": c.nombre, "celular": c.celular, "correo": c.correo,
            "fechaAutorizacion": c.fechaAutorizacion.isoformat(), "estado": c.estado}

    def existe(self, documento) -> bool:
        return self._indice(documento) in self._almacen

    def buscarPorDocumento(self, documento, rol):
        if rol not in self.ROLES_COMPLETOS:
            self.accesos.append((rol, "denegado"))
            raise AccesoDenegado(f"El rol {rol} no puede ver datos del cliente")
        r = self._almacen[self._indice(documento)]
        self.accesos.append((rol, "permitido"))
        return {"documento": self._descifrar(r["documento"]), "ingresoMensual": int(self._descifrar(r["ingresoMensual"])),
                "nombre": r["nombre"], "celular": r["celular"], "correo": r["correo"], "estado": r["estado"]}

    def almacenamiento_crudo(self) -> str:
        return json.dumps(self._almacen)


@dataclass
class Rechazo:
    motivo: str
    regla: str
    fecha: datetime


class RegistroRechazos:
    """RF11: cada rechazo guarda motivo exacto, regla y fecha."""
    def __init__(self, reloj=datetime.now): self._reloj, self._rechazos = reloj, []
    def registrar(self, motivo, regla): self._rechazos.append(Rechazo(motivo, regla, self._reloj()))
    def todos(self): return list(self._rechazos)


@dataclass
class ResultadoRegistro:
    exitoso: bool
    estado: str
    mensaje: str


REGLAS = {"Rechazado por identidad": "RF01", "Rechazado por listas": "RF04"}


class ControladorRegistrarCliente:
    """Controlador de caso de uso: recuerda la autorización entre operaciones; delega en los expertos."""
    def __init__(self, verificacion, registro, rechazos, reloj=datetime.now):
        self.verificacion, self.registro, self.rechazos, self.hoy = verificacion, registro, rechazos, reloj
        self.fechaAutorizacion = None

    def autorizarTratamientoDatos(self, acepta):
        if not acepta:                                      # 1
            self.fechaAutorizacion = None                   # 2
            return False                                    # 3
        self.fechaAutorizacion = self.hoy()                 # 4
        return True                                         # 5
                                                            # 6 fin

    def registrarCliente(self, documento, nombre, celular, correo, ingresoMensual, fotoKB):
        if self.fechaAutorizacion is None:
            return ResultadoRegistro(False, "Sin autorización", "Debe autorizar el tratamiento de datos.")
        if not correo:                                      # RF03 / diccionario: correo obligatorio
            return ResultadoRegistro(False, "Datos incompletos", "Falta el correo electrónico.")
        if not ValidadorDatos.fotoValida(fotoKB):
            return ResultadoRegistro(False, "Foto inválida", "La foto del documento debe pesar 300 KB o menos.")
        if self.registro.existe(documento):
            return ResultadoRegistro(False, "Ya registrado", "Este documento ya está registrado.")
        v = self.verificacion.verificar(documento, nombre)
        if v.estado == "Rechazado por identidad":
            self.rechazos.registrar(v.motivo, REGLAS[v.estado])
            return ResultadoRegistro(False, v.estado, "No pudimos validar su identidad. Revise sus datos.")
        if v.estado == "Rechazado por listas":
            self.rechazos.registrar(v.motivo, REGLAS[v.estado])
            return ResultadoRegistro(False, "Rechazado", "No fue posible completar su registro.")
        estado = "Registrado" if v.estado == "Verificado" else v.estado
        self.registro.guardar(Cliente(documento, nombre, celular, correo, ingresoMensual,
                                      self.fechaAutorizacion, estado))
        if estado == "Registrado":
            return ResultadoRegistro(True, estado, "Registro exitoso.")
        return ResultadoRegistro(False, estado, "Su registro está en revisión. Le avisaremos.")
