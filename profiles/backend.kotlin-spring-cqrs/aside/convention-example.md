<!-- Not injected. The code example the Kotlin convention carried from DEC-2026-12-11-03 until 2026-12-11, kept here
aside (user, 2026-12-11): six runs with it and six without showed no gain from it in hidden tests or in how alike the
runs' shapes were. The wizard reads convention.<locale>.md / convention.md only, so this file reaches no agent (it sits in aside/ so that no convention*.md glob picks it up).
tools/tests/test_install_checks.py keeps it passing the profile's own structure check. -->

### Example

One domain `foo` with two entities, `Foo` and `FooBar`. The names are placeholders: take yours from your specification. LM1 holds what is inherited, and the entities themselves are in L2.

```
component/   TransactionPort.kt  FooRule.kt        L1   a port with no framework type · a pure rule
inherite/    BaseEntity.kt  TransactionConfig.kt   LM1  what entities inherit · the port's implementation
data/foo/    Foo.kt  FooRepository.kt  FooCommandService.kt  FooQueryService.kt              L2  the set of Foo
             FooCreated.kt  FooSummary.kt                                                        the plain result types its services return
             FooBar.kt  FooBarRepository.kt  FooBarCommandService.kt  FooBarQueryService.kt      the set of FooBar
coordinate/foo/  FooQueryCoordinator.kt            LM2  Foo with its FooBar rows, reused by several composites
composite/foo/   FooCompositeService.kt            L3   one piece of work
controller/      FooController.kt                  Route
```

```kotlin
// data/foo/Foo.kt — the entity: the entity's own name, inherits the LM1 base, stays inside L2
@Entity
internal class Foo(var name: String, var amount: Long) : BaseEntity()

// data/foo/FooRepository.kt — this one entity's store
internal interface FooRepository : JpaRepository<Foo, Long>

// data/foo/FooCreated.kt — the plain result type the command service returns (one public class per file)
data class FooCreated(val id: Long)

// data/foo/FooCommandService.kt — one operation on Foo, inside the caller's transaction; returns a plain result, never the entity
@Service
class FooCommandService internal constructor(private val repository: FooRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun create(name: String, amount: Long): FooCreated = FooCreated(repository.save(Foo(name, amount)).id!!)
}

// data/foo/FooSummary.kt — the plain result type the query service returns
data class FooSummary(val id: Long, val name: String, val amount: Long)

// data/foo/FooQueryService.kt — reads only
@Service
@Transactional(readOnly = true)
class FooQueryService internal constructor(private val repository: FooRepository) {
    fun get(id: Long): FooSummary? = repository.findByIdOrNull(id)?.let { FooSummary(it.id!!, it.name, it.amount) }
}

// composite/foo/FooCompositeService.kt — where two entities meet: opens the transaction, computes with L1, calls each entity's own service
@Service
class FooCompositeService(
    private val tx: TransactionPort,
    private val foos: FooCommandService,
    private val bars: FooBarCommandService,
) {
    fun register(name: String, amount: Long, labels: List<String>): Long = tx.inTransaction {
        val foo = foos.create(name, FooRule.requirePositive(amount))
        labels.forEach { bars.add(foo.id, it) }
        foo.id
    }
}

// controller/FooController.kt — receives the request and calls one use case; knows only L3
@RestController
class FooController(private val foos: FooCompositeService) {
    @PostMapping("/foos")
    fun register(@RequestBody req: RegisterFooRequest): Map<String, Long> = mapOf("id" to foos.register(req.name, req.amount, req.labels))
}
```
