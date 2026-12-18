from dataclasses import dataclass


@dataclass
class RegistroTurno:
    """Registro/estructura equivalente a struct/record para un turno."""
    cedula: str
    nombres: str
    edad: int
    especialidad: str
    dia_idx: int
    horario_idx: int
    valor_consulta: float
    prioritaria: bool
    codigo_categoria: str  # Ej: 'G' (General), 'P' (Prioritaria)


class PacienteTurno:
    """Clase encapsulada que representa y valida los datos de un turno."""

    def __init__(
        self,
        cedula: str,
        nombres: str,
        edad: int,
        especialidad: str,
        dia_idx: int,
        horario_idx: int,
        valor_consulta: float,
        prioritaria: bool,
    ) -> None:
        self.__cedula = ""
        self.__nombres = ""
        self.__edad = 0
        self.__especialidad = ""
        self.__dia_idx = 0
        self.__horario_idx = 0
        self.__valor_consulta = 0.0
        self.__prioritaria = False

        self.set_datos(
            cedula,
            nombres,
            edad,
            especialidad,
            dia_idx,
            horario_idx,
            valor_consulta,
            prioritaria,
        )

    def set_datos(
        self,
        cedula: str,
        nombres: str,
        edad: int,
        especialidad: str,
        dia_idx: int,
        horario_idx: int,
        valor_consulta: float,
        prioritaria: bool,
    ) -> None:
        cedula_limpia = cedula.strip()
        if not (cedula_limpia.isdigit() and len(cedula_limpia) == 10):
            raise ValueError("La cédula debe tener exactamente 10 dígitos numéricos.")
        if not nombres.strip():
            raise ValueError("El nombre del paciente no puede estar vacío.")
        if not (0 <= edad <= 120):
            raise ValueError("La edad debe estar entre 0 y 120.")
        if not especialidad.strip():
            raise ValueError("La especialidad no puede estar vacía.")
        if valor_consulta < 0:
            raise ValueError("El valor de la consulta no puede ser negativo.")

        self.__cedula = cedula_limpia
        self.__nombres = nombres.strip()
        self.__edad = int(edad)
        self.__especialidad = especialidad.strip()
        self.__dia_idx = int(dia_idx)
        self.__horario_idx = int(horario_idx)
        self.__valor_consulta = float(valor_consulta)
        self.__prioritaria = bool(prioritaria)

    def to_registro(self) -> RegistroTurno:
        # Conversión de tipo lógico/entero a carácter de clasificación
        tipo_char: str = "P" if self.__prioritaria else "G"
        return RegistroTurno(
            cedula=self.__cedula,
            nombres=self.__nombres,
            edad=self.__edad,
            especialidad=self.__especialidad,
            dia_idx=self.__dia_idx,
            horario_idx=self.__horario_idx,
            valor_consulta=self.__valor_consulta,
            prioritaria=self.__prioritaria,
            codigo_categoria=tipo_char,
        )

    @property
    def cedula(self) -> str:
        return self.__cedula

    @property
    def especialidad(self) -> str:
        return self.__especialidad


class GestorClinica:
    """Administra el vector fijo de turnos y la matriz de disponibilidad."""

    DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")
    HORARIOS = ("08:00", "09:00", "10:00", "11:00", "14:00", "15:00")

    def __init__(self, capacidad_maxima: int = 30) -> None:
        self.__capacidad = capacidad_maxima
        # Vector de tamaño fijo preasignado (sin crecer dinámicamente)
        self.__vector_turnos: list[RegistroTurno | None] = [None] * capacidad_maxima
        self.__total_registrados = 0
        # Matriz [dias][horarios]: 0 = disponible, 1 = ocupado
        self.__matriz_disponibilidad: list[list[int]] = [
            [0 for _ in self.HORARIOS] for _ in self.DIAS
        ]

    def registrar_turno(self, turno: PacienteTurno) -> None:
        if self.__total_registrados >= self.__capacidad:
            raise OverflowError("El vector de turnos alcanzó su capacidad máxima.")

        reg = turno.to_registro()
        if not (0 <= reg.dia_idx < len(self.DIAS) and 0 <= reg.horario_idx < len(self.HORARIOS)):
            raise IndexError("Día o franja horaria fuera de rango.")

        if self.__matriz_disponibilidad[reg.dia_idx][reg.horario_idx] == 1:
            raise ValueError("Ese día y horario ya están ocupados.")

        self.__vector_turnos[self.__total_registrados] = reg
        self.__total_registrados += 1
        self.__matriz_disponibilidad[reg.dia_idx][reg.horario_idx] = 1

    def visualizar_turnos(self) -> None:
        if self.__total_registrados == 0:
            print("\nNo hay turnos registrados.")
            return

        print("\n--- TURNOS REGISTRADOS ---")
        for i in range(self.__total_registrados):
            r = self.__vector_turnos[i]
            assert r is not None
            dia = self.DIAS[r.dia_idx]
            hora = self.HORARIOS[r.horario_idx]
            prio = "Sí" if r.prioritaria else "No"
            print(
                f"[{i + 1}] Cédula: {r.cedula} | Paciente: {r.nombres} | "
                f"Edad: {r.edad} | Esp: {r.especialidad} | {dia} {hora} | "
                f"${r.valor_consulta:.2f} | Prioritaria: {prio} ({r.codigo_categoria})"
            )

    def consultar_por_criterio(self, criterio: str, valor: str) -> None:
        valor_norm = valor.strip().lower()
        encontrados = 0

        for i in range(self.__total_registrados):
            r = self.__vector_turnos[i]
            assert r is not None
            coincide = (
                (criterio == "cedula" and r.cedula == valor_norm)
                or (criterio == "especialidad" and r.especialidad.lower() == valor_norm)
            )
            if coincide:
                encontrados += 1
                print(
                    f"- {r.nombres} ({r.cedula}) | {r.especialidad} | "
                    f"{self.DIAS[r.dia_idx]} {self.HORARIOS[r.horario_idx]} | ${r.valor_consulta:.2f}"
                )

        if encontrados == 0:
            print("No se encontraron coincidencias.")

    def reporte_resumen(self) -> None:
        total_slots = len(self.DIAS) * len(self.HORARIOS)
        ocupados = sum(sum(fila) for fila in self.__matriz_disponibilidad)
        libres = total_slots - ocupados

        ingresos = 0.0
        for i in range(self.__total_registrados):
            r = self.__vector_turnos[i]
            assert r is not None
            ingresos += r.valor_consulta

        promedio = ingresos / self.__total_registrados if self.__total_registrados > 0 else 0.0

        print("\n--- MATRIZ DE DISPONIBILIDAD (0=Libre, 1=Ocupado) ---")
        encabezado = "Día        | " + " ".join(f"{h:>5}" for h in self.HORARIOS)
        print(encabezado)
        print("-" * len(encabezado))
        for d_idx, dia in enumerate(self.DIAS):
            fila_str = " ".join(f"{val:>5}" for val in self.__matriz_disponibilidad[d_idx])
            print(f"{dia:<10} | {fila_str}")

        print(f"\nTurnos registrados: {self.__total_registrados}/{self.__capacidad}")
        print(f"Slots libres: {libres} | Ocupados: {ocupados}")
        print(f"Ingresos acumulados: ${ingresos:.2f} | Promedio por turno: ${promedio:.2f}")


def leer_entero_rango(mensaje: str, minimo: int, maximo: int) -> int:
    while True:
        try:
            # Conversión explícita de str a int
            valor = int(input(mensaje).strip())
            if minimo <= valor <= maximo:
                return valor
            print(f"Ingrese un número entre {minimo} y {maximo}.")
        except ValueError:
            print("Entrada inválida: debe ingresar un número entero.")


def leer_flotante_minimo(mensaje: str, minimo: float) -> float:
    while True:
        try:
            valor = float(input(mensaje).replace(",", ".").strip())
            if valor >= minimo:
                return valor
            print(f"Ingrese un valor mayor o igual a {minimo}.")
        except ValueError:
            print("Entrada inválida: debe ingresar un número real.")


def menu() -> None:
    gestor = GestorClinica(capacidad_maxima=30)

    while True:
        print("\n=== CLÍNICA - GESTIÓN DE TURNOS ===")
        print("1. Registrar turno")
        print("2. Visualizar turnos")
        print("3. Consultar por criterio (cédula / especialidad)")
        print("4. Mostrar reporte de resumen y matriz")
        print("5. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            try:
                cedula = input("Cédula (10 dígitos): ")
                nombres = input("Nombres completos: ")
                edad = leer_entero_rango("Edad: ", 0, 120)
                especialidad = input("Especialidad: ")

                print("Días:", ", ".join(f"{i}={d}" for i, d in enumerate(GestorClinica.DIAS)))
                dia_idx = leer_entero_rango("Índice de día: ", 0, len(GestorClinica.DIAS) - 1)

                print("Horarios:", ", ".join(f"{i}={h}" for i, h in enumerate(GestorClinica.HORARIOS)))
                horario_idx = leer_entero_rango("Índice de horario: ", 0, len(GestorClinica.HORARIOS) - 1)

                valor = leer_flotante_minimo("Valor de la consulta: ", 0.0)
                prio_txt = input("¿Atención prioritaria? (s/n): ").strip().lower()
                prioritaria = prio_txt in ("s", "si", "sí", "true", "1")

                turno = PacienteTurno(
                    cedula, nombres, edad, especialidad, dia_idx, horario_idx, valor, prioritaria
                )
                gestor.registrar_turno(turno)
                print("Turno registrado correctamente.")
            except (ValueError, OverflowError, IndexError) as exc:
                print(f"Error al registrar: {exc}")

        elif opcion == "2":
            gestor.visualizar_turnos()

        elif opcion == "3":
            criterio = input("Buscar por 'cedula' o 'especialidad': ").strip().lower()
            if criterio not in ("cedula", "especialidad"):
                print("Criterio no válido.")
                continue
            valor = input("Valor a buscar: ")
            gestor.consultar_por_criterio(criterio, valor)

        elif opcion == "4":
            gestor.reporte_resumen()

        elif opcion == "5":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción inválida. Intente nuevamente.")


if __name__ == "__main__":
    menu()
    