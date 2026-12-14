# Backend Go — Proyección del modelo conceptual

> Canónico: strata-kit `profiles/backend.go-service/docs/es/backend-go.md` (2026-10-29, DEC-2026-10-29-06 — la disposición cambió a paquetes por capa el 2026-12-11, DEC-2026-12-11-09)
> Modelo conceptual: `core/docs/es/architecture/backend-cqrs.md` — el significado de las capas, la dirección de dependencia y la prohibición de referencias en el mismo nivel se definen allí. Este documento solo decide cómo se expresan en Go.

## Resumen

- La unidad de encapsulación en Go es el **paquete**. Por eso las capas se expresan como **rutas de paquete** bajo `internal/`: hay un directorio por capa (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`) y cada preocupación (un dominio o una parte de él) es un paquete dentro de él. Como la capa es un paquete, la dirección la hacen cumplir el compilador y la comprobación de imports, no la revisión.
- La disposición que pone un paquete de funcionalidad por dominio y expresa las capas dentro de él como **archivos por rol** (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`) no es la predeterminada. Queda solo como la disposición que conserva tal cual un proyecto que ya contiene así su almacenamiento y sus casos de uso ("Código existente", en la sección Disposición de abajo).
- Stack de referencia: `net/http` estándar (enrutamiento por patrones de Go 1.22), `pgx`, `sqlc` (genera funciones de consulta tipadas a partir de SQL), `log/slog`. Un framework (gin, echo) es opcional y la proyección es la misma.
- Las interfaces se definen **en el lado que las usa** y se mantienen pequeñas ("accept interfaces, return structs"). Es el mismo principio de la arquitectura hexagonal según el cual el puerto pertenece al consumidor. No se crea una interfaz por struct por adelantado.
- Los límites los hacen cumplir el compilador (sin imports circulares), el directorio `internal/`, los identificadores en minúscula y `depguard` (golangci-lint).

## Disposición

```
cmd/api/main.go                 Ensamblado de Route — arranque del servidor, conexión de dependencias (DI escrita a mano). El único lugar que elige las implementaciones
internal/
  kit/                          L1 — funciones puras, códigos de error, tipos de valor, tipos pequeños que las preocupaciones se muestran entre sí (sin imports de framework)
  platform/                     LM1 — pool de db, ayudante de transacción (WithTx), configuración, configuración de logs (pgxpool, slog)
  dataservice/
    order/                      L2 — paquete que posee las tablas de una preocupación: store en minúscula, CommandService, QueryService, tipos de entidad
      models.go                 tipos que no son entidades — modelos de lectura, tipos de estado y de resultado que el servicio pasa hacia arriba
      internal/db/              salida generada de sqlc
    ledger/ …
  coordinate/
    payment/                    LM2 — combinación que comparten varios casos de uso (solo cuando la necesita un segundo caso de uso)
  usecase/
    order/                      L3 — caso de uso: agrupa servicios de datos, calcula, da forma al resultado y abre la transacción
  handler/                      Route — handler: validación, conversión de respuesta, mapeo de errores, solo importa usecase
```

| Capa conceptual | En Go | Nombre | Qué puede referenciar |
|---|---|---|---|
| L1 | `internal/kit`, y un paquete por cada tecnología externa (firma de tokens, correo, almacenamiento de objetos) que la envuelve | `PageRequest`, `func Convert(...)` | no referencia nada de este módulo |
| LM1 | `internal/platform` | `NewPool`, `WithTx` | L1 |
| L2 nivel inferior | el store de `internal/dataservice/<preocupación>` — envoltorio de los `Queries` de sqlc | `type store struct{ q *db.Queries }` (minúscula: oculto fuera del paquete) | L1, LM1 — otros paquetes de `dataservice` no |
| L2 nivel superior | los tipos de servicio del mismo paquete | `order.CommandService`, `order.QueryService` (si un paquete tiene varias tablas, `ItemCommandService`, `ItemQueryService`) | lo mismo que arriba |
| LM2 | `internal/coordinate/<preocupación>` | `PaymentCoordinator` | L2 e inferiores — otros paquetes de `coordinate` no |
| L3 | `internal/usecase/<preocupación>` | `type CommandCompositeService struct` | LM2, L2, L1 — otros paquetes de `usecase` no |
| Route | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` | L3 |

- Un paquete de servicio de datos lleva el nombre de una **preocupación**, no el de una tabla (`dataservice/order`, `dataservice/ledger`). Las tablas que sostienen una misma preocupación pueden ir juntas en un paquete, pero cada tabla tiene **exactamente un dueño** y ningún otro paquete la lee ni la escribe. El esquema, se agrupe como se agrupe en el código, se guarda en **un archivo por tabla** (`<table>.sql` o `<table>.hcl`), y cada archivo anota el servicio de datos que es su dueño.
- El store es un **tipo en minúscula**, así que ningún otro paquete puede usarlo. El código en el que un caso de uso llega al store no compila. El código generado por sqlc siempre se exporta en mayúscula, así que se coloca en `internal/dataservice/<preocupación>/internal/db` para ocultarlo con la regla `internal` de Go.
- El tipo que describe la forma de una fila almacenada lleva el nombre propio de la entidad (`Order`, sin sufijo `Row`, `Entity` ni `Model`). Si la especificación ya dio el tipo de la fila de esa tabla, ese tipo es la entidad. La entidad puede subir hasta la capa que llama al servicio y se detiene antes del camino de entrada (Route).
- Que dos servicios del mismo paquete se usen entre sí no lo ven ni el compilador ni la comprobación de imports. **La prohibición de referencias en el mismo nivel se hace cumplir con la revisión y con las pruebas del paquete**: los tipos del nivel superior de L2 no se tienen entre sí como campos, y `store` no conoce los tipos de servicio.
- Evita el tartamudeo en los nombres: `order.CommandService`, no `order.OrderService`. La capa ya está en la ruta, así que no se repite en el nombre del paquete (`dataservice/order`, no `dataservice/orderdata`). No se crean paquetes `util`, `common`, `helper` ni `manager`.
- **Código existente.** Si hay una disposición no se decide por si existen archivos, sino por lo que el código ya contiene. Si lo que lee y escribe el almacenamiento y lo que lo llama para llevar a cabo un trabajo ya están en paquetes o archivos por rol propios, la disposición existe. En ese caso se sigue esa disposición y las reglas de import del propio proyecto, y no se vuelven a disponer los paquetes existentes ni se divide un servicio de datos por tabla (solo se hace cuando esa es la tarea). Si solo hay un archivo de entrada, los tipos de contrato recibidos, configuración y herramientas de prueba, o si todo está plano en un solo paquete, no hay disposición y el código se coloca según la tabla de arriba. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación, y las sesiones posteriores leen ese archivo. Un dueño por tabla, ningún import hacia los lados y la regla de las funciones constructoras de abajo se cumplen en ambos casos desde la primera modificación.

## Dependencias e interfaces

```go
// internal/usecase/order/place.go — L3
type CommandCompositeService struct {
    pool     *pgxpool.Pool
    orders   *orderdata.CommandService          // internal/dataservice/order
    payments *paymentcoord.PaymentCoordinator   // internal/coordinate/payment — combinación que también usan otros casos de uso
}

func NewCommandCompositeService(pool *pgxpool.Pool, orders *orderdata.CommandService, payments *paymentcoord.PaymentCoordinator) *CommandCompositeService {
    return &CommandCompositeService{pool: pool, orders: orders, payments: payments}
}

func (s *CommandCompositeService) PlaceOrder(ctx context.Context, in PlaceOrderInput) (PlaceOrderResult, error) {
    var out PlaceOrderResult
    err := platform.WithTx(ctx, s.pool, func(tx pgx.Tx) error {
        o, err := s.orders.Create(ctx, tx, in.toNew())
        if err != nil { return err }
        out = resultOf(o)
        return s.payments.Authorize(ctx, tx, o.ID, in.Total)
    })
    return out, err
}
```

- Los paquetes de `dataservice` no se importan entre sí, ni los de `coordinate`, ni los de `usecase` (L3 ↔ L3 está prohibido). Go prohíbe los imports circulares, así que, junto con estas reglas, las dependencias solo apuntan hacia abajo. Un caso de uso llega a otra preocupación solo hacia abajo: llama al servicio de datos de esa preocupación, o pasa por una combinación (`<Concern>Coordinator`) que los dos casos de uso llaman. Para rodear esta prohibición no se pasa un caso de uso a otro como interfaz: la parte compartida se baja a una combinación.
- Una combinación no tiene estado y no abre transacciones. Se ejecuta dentro de la transacción que abrió quien la llamó.
- No crees una interfaz por struct por adelantado. Las interfaces existen solo en los límites que necesitan sustitución (dobles de prueba, implementaciones alternativas).
- `cmd/<app>/main.go` lo construye todo y entrega las implementaciones. En ningún otro lugar se eligen implementaciones.
- Fuera de su propio paquete, un tipo se construye con su función constructora (`New<Type>(...)`), no con un literal de struct. Cuando se añade una dependencia a un tipo que ya se construye y se usa en otros lugares, el ensamblado existente debe seguir funcionando sin modificarse: la función constructora da un valor por defecto, o la dependencia se obtiene de algo que el tipo ya tiene. Un campo añadido no debe provocar un pánico cuando no se ha rellenado (en Go, un literal de struct al que le falta un campo compila y solo falla al ejecutarse).

## Comandos y consultas

- Escritura: los métodos de `CommandService` no abren transacciones por su cuenta: se ejecutan dentro de la transacción que reciben (ligan a esa transacción los `Queries` de sqlc de su propio paquete). El caso de uso (L3) abre el conjunto con `platform.WithTx` y lo pasa hacia abajo (DEC-2026-12-09-11).
- Lectura: `QueryService` puede devolver tal cual el resultado de las funciones de consulta generadas por sqlc (incluidos los joins). No tiene que pasar por tipos de entidad, y esos modelos de lectura se colocan en `models.go`.
- Camino de entrada: lo que un handler recibe y devuelve son tipos definidos para ese fin, no entidades. Los tipos que solo se usan allí llevan un sufijo que distingue lo que entra de lo que sale (`Req` y `Res`, o `Params` y `Result`).

## Cumplimiento

| Qué | Herramienta |
|---|---|
| Dirección de las capas; sin imports entre paquetes de `dataservice`, ni entre los de `coordinate`, ni entre los de `usecase`; `handler` solo importa `usecase`; `kit` no importa nada de este módulo | reglas `depguard` de `golangci-lint` (por ruta de paquete). Se instalan una vez: `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<ruta del módulo> --apply`. Un proyecto que usa `go-arch-lint` escribe allí las mismas reglas |
| Reglas de import de un proyecto que conserva la disposición de archivos por rol | el mismo comando de instalación con `--choice depguard-rolefiles` |
| Bloquear la exposición fuera del paquete | identificadores en minúscula, `internal/` — la comprobación no necesita mirarlo aparte |
| Dependencias circulares | el compilador |
| Referencias entre dos servicios del mismo paquete | ninguna herramienta — la revisión y las pruebas del paquete |
| Formato y comprobaciones estáticas | `gofmt`, `go vet`, `staticcheck` |
| Pruebas | `go test ./...` (store contra un PG real mediante testcontainers) |

Si la comprobación bloquea un import, se cambia el diseño, no la comprobación. Las plantillas y el registro de verificación están en `profiles/backend.go-service/enforcement/README.md`.

## Marcadores

En Go, el marcador va en el comentario godoc sin el `@` (`core/rules/naming-convention.yaml` markers.language_format.go, `core/docs/es/conventions/strata-markers.md`):

```go
// strata:port L2-QueryService
type QueryService struct{ … }
```
