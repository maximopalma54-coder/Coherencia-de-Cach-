from dataclasses import dataclass, field


@dataclass
class Line:
    """
    Representa una línea de la memoria caché.

    Cada línea almacena el estado de coherencia, la etiqueta
    que identifica al bloque de memoria y los datos contenidos
    en dicho bloque.

    Atributos:
        state: Estado de coherencia (M, O, E, S o I).
        tag: Etiqueta que identifica el bloque almacenado.
        data: Lista de palabras contenidas en el bloque.
    """

    # Todas las líneas comienzan en estado Invalid (I).
    state: str = 'I'

    # Una etiqueta de -1 indica que inicialmente no existe
    # un bloque de memoria asignado a la línea.
    tag: int = -1

    # Cada línea dispone de una lista de datos independiente.
    data: list = field(default_factory=list)


class Cache:
    """
    Representa la memoria caché privada de un procesador.

    Utiliza una organización de correspondencia directa,
    en la cual cada bloque de memoria principal puede ocupar
    únicamente una posición dentro de la caché.

    Sus principales funciones son:
        - Inicializar las líneas de caché.
        - Decodificar direcciones de memoria.
        - Buscar bloques válidos.
        - Reconstruir la dirección base de un bloque.
        - Instalar nuevos bloques en la caché.
    """

    def __init__(self, config):
        """
        Inicializa la memoria caché de acuerdo con la
        configuración del simulador.

        Parámetros:
            config: Objeto que contiene los parámetros
                    de configuración del sistema.
        """

        # Tamaño de cada bloque expresado en bytes.
        self.block = config.block

        # Calcular el número de conjuntos de la caché.
        # Al utilizar correspondencia directa, cada conjunto
        # contiene exactamente una línea.
        self.sets = config.cache // config.block

        # Inicializar todas las líneas en estado Invalid (I).
        self.lines = [Line() for _ in range(self.sets)]

    def decode_address(self, address):
        """
        Descompone una dirección de memoria en los elementos
        necesarios para localizar un bloque dentro de la caché.

        Parámetros:
            address: Dirección de memoria expresada como entero.

        Retorna:
            index: Índice de la línea dentro de la caché.
            tag: Etiqueta que identifica el bloque de memoria.
            offset // 4: Posición de la palabra dentro del bloque.
            number * self.block: Dirección base del bloque.
        """

        # Calcular el número de bloque y el desplazamiento
        # en bytes dentro del mismo.
        number, offset = divmod(address, self.block)

        # Obtener la etiqueta y el índice mediante la
        # organización de correspondencia directa.
        tag, index = divmod(number, self.sets)

        # Convertir el desplazamiento de bytes a palabras.
        # Cada palabra está compuesta por 4 bytes.
        #
        # La dirección base se obtiene multiplicando el
        # número de bloque por su tamaño en bytes.
        return index, tag, offset // 4, number * self.block

    def lookup(self, address):
        """
        Busca una copia válida de un bloque en la memoria caché.

        Para considerar que un bloque está presente, deben
        cumplirse dos condiciones:

            1. La etiqueta debe coincidir con la solicitada.
            2. El estado de la línea debe ser distinto de I.

        Parámetros:
            address: Dirección de memoria solicitada.

        Retorna:
            line: Línea de caché correspondiente al bloque,
                  si existe una copia válida.
            None: Si el bloque no está presente o es inválido.
        """

        # Obtener el índice y la etiqueta de la dirección.
        index, tag, _, _ = self.decode_address(address)

        # Recuperar la línea correspondiente al índice.
        line = self.lines[index]

        # Verificar que la etiqueta coincida y que la línea
        # se encuentre en un estado válido.
        return line if line.tag == tag and line.state != 'I' else None

    def base(self, index, line):
        """
        Reconstruye la dirección base del bloque almacenado
        en una línea de caché.

        Esta operación es necesaria durante el reemplazo de
        bloques modificados, ya que permite identificar la
        dirección de memoria en la que debe realizarse
        una escritura de vuelta (writeback).

        Parámetros:
            index: Índice de la línea dentro de la caché.
            line: Línea que contiene el bloque almacenado.

        Retorna:
            Dirección base del bloque en memoria principal.
        """

        # Reconstruir el número de bloque a partir de
        # la etiqueta y el índice de la línea.
        #
        # Número de bloque = etiqueta * conjuntos + índice
        #
        # Dirección base = número de bloque * tamaño de bloque
        return (line.tag * self.sets + index) * self.block

    def install_block(self, address, state, data):
        """
        Instala un nuevo bloque de memoria en la caché.

        Debido a la correspondencia directa, el bloque se
        coloca en la posición determinada por su dirección.

        Parámetros:
            address: Dirección de memoria del bloque.
            state: Estado de coherencia asignado al bloque.
            data: Lista de palabras que contiene el bloque.

        Retorna:
            line: Nueva línea instalada en la caché.

        Nota:
            El tratamiento del bloque anterior, incluyendo
            un posible writeback, debe realizarse antes de
            invocar este método.
        """

        # Obtener el índice y la etiqueta del nuevo bloque.
        index, tag, _, _ = self.decode_address(address)

        # Crear una nueva línea con el estado, la etiqueta
        # y una copia independiente de los datos.
        #
        # La copia evita que distintas cachés compartan
        # accidentalmente la misma referencia de memoria.
        line = Line(state, tag, list(data))

        # Colocar la nueva línea en la posición correspondiente.
        self.lines[index] = line

        # Retornar la línea instalada.
        return line
