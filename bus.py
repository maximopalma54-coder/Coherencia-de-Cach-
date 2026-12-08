class Bus:
    """
    Representa el bus compartido del sistema multiprocesador.

    Se encarga de gestionar la comunicación entre las memorias caché
    privadas y la memoria principal, aplicando las reglas del protocolo
    de coherencia seleccionado (MSI, MESI o MOESI).

    Sus principales funciones son:
        - Procesar las solicitudes BusRd, BusRdX y BusUpgr.
        - Consultar los estados de las demás memorias caché.
        - Gestionar las intervenciones e invalidaciones.
        - Actualizar la memoria principal cuando sea necesario.
        - Realizar escrituras de vuelta (writebacks).
        - Registrar las métricas de coherencia.
    """

    def __init__(self, caches, memory, protocol, metrics):
        """
        Inicializa los componentes asociados al bus.

        Parámetros:
            caches: Lista de memorias caché de los procesadores.
            memory: Instancia de la memoria principal.
            protocol: Protocolo de coherencia seleccionado.
            metrics: Objeto encargado de registrar las métricas.
        """

        self.caches = caches
        self.memory = memory
        self.protocol = protocol
        self.metrics = metrics

        # Permite omitir deliberadamente las invalidaciones de BusRdX
        # para comprobar el funcionamiento del verificador de coherencia.
        # Se utiliza únicamente durante las pruebas negativas.
        self.skip_invalidation = False

    def request(self, sender, message, base):
        """
        Procesa una solicitud de coherencia enviada por un procesador.

        Parámetros:
            sender: Identificador del procesador solicitante.
            message: Tipo de mensaje (BusRd, BusRdX o BusUpgr).
            base: Dirección base del bloque de memoria solicitado.

        Retorna:
            data: Datos del bloque solicitado, si existe transferencia.
            source: Origen de los datos (procesador o memoria principal).
            shared: Indica si otra caché tenía una copia válida del bloque
                    al momento de procesar la solicitud.

        Excepciones:
            RuntimeError: Se genera cuando más de una caché intenta
                          suministrar los datos del mismo bloque.
        """

        # Obtener una referencia a los contadores de métricas.
        c = self.metrics.count

        # Incrementar el contador del mensaje recibido.
        c[message.lower()] += 1

        # Inicializar las variables asociadas a la solicitud.
        data = None
        source = None
        shared = False

        # Recorrer las memorias caché conectadas al bus compartido.
        for p, cache in enumerate(self.caches):

            # Excluir la caché del procesador que originó la solicitud.
            if p == sender:
                continue

            # Buscar una copia válida del bloque solicitado.
            line = cache.lookup(base)

            # Si la caché no contiene el bloque, continuar con la siguiente.
            if line is None:
                continue

            # Indicar que existe otra copia válida del bloque.
            shared = True

            # Consultar las reglas de transición del protocolo seleccionado.
            # new: Nuevo estado de la línea.
            # supplies: Indica si la caché debe suministrar los datos.
            # updates: Indica si debe actualizarse la memoria principal.
            new, supplies, updates = self.protocol.on_bus_event(
                line.state, message
            )

            # Gestionar la intervención de una caché que suministra datos.
            if supplies:

                # Verificar que no exista más de una fuente de datos.
                if data is not None:
                    raise RuntimeError('Más de una fuente de datos')

                # Copiar los datos del bloque e identificar su procedencia.
                # Se crea una copia para evitar compartir referencias.
                data = list(line.data)
                source = f'P{p}'

                # Registrar la intervención entre memorias caché.
                c['intervenciones'] += 1

            # Actualizar la memoria principal cuando el protocolo
            # de coherencia así lo requiera.
            if updates:

                self.memory.write_block(base, line.data)

                # Registrar la actualización de memoria durante
                # una intervención.
                c['act_memoria'] += 1

            # Gestionar la invalidación de la línea de caché.
            # Durante las pruebas negativas se puede omitir
            # intencionalmente la invalidación asociada a BusRdX.
            if new == 'I' and not (
                self.skip_invalidation and message == 'BusRdX'
            ):

                # Registrar la invalidación y cambiar el estado a Invalid.
                c['invalidaciones'] += 1
                line.state = 'I'

            # Actualizar el estado cuando la transición no corresponde
            # a una invalidación.
            elif new != 'I':
                line.state = new

        # Si ninguna caché suministró los datos, recuperar el bloque
        # directamente desde la memoria principal.
        #
        # BusUpgr constituye una excepción, ya que el procesador
        # solicitante posee el bloque y únicamente requiere permiso
        # para modificarlo.
        if message != 'BusUpgr' and data is None:

            data = self.memory.read_block(base)
            source = 'memoria'

        # Retornar los datos, su procedencia y el indicador de compartición.
        return data, source, shared

    def writeback(self, base, data):
        """
        Realiza una escritura de vuelta en la memoria principal.

        Esta operación se utiliza cuando se desaloja un bloque modificado
        cuya información debe conservarse en memoria principal.

        Estados que requieren writeback por reemplazo:
            MSI:   Modified (M).
            MESI:  Modified (M).
            MOESI: Modified (M) y Owned (O).

        Parámetros:
            base: Dirección base del bloque desalojado.
            data: Datos contenidos en el bloque.
        """

        # Escribir el bloque completo en la memoria principal.
        self.memory.write_block(base, data)

        # Incrementar el contador de escrituras de vuelta por reemplazo.
        self.metrics.count['writebacks'] += 1