"""DEC-2026-12-10-05: installing the profile's structure check is a step; it lists before it writes, fills the
placeholders, never overwrites a file with other content, and every profile's install.yaml names templates that exist."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))

import install_checks  # noqa: E402


class InstallChecksTest(unittest.TestCase):
    def test_every_manifest_names_existing_templates_and_a_default(self):
        manifests = sorted((KIT / "profiles").glob("*/enforcement/install.yaml"))
        self.assertTrue(manifests)
        for m in manifests:
            checks = yaml.safe_load(m.read_text(encoding="utf-8"))["checks"]
            self.assertIn(checks["default"], checks["choices"], m)
            for name, c in checks["choices"].items():
                self.assertTrue(c.get("title") and c.get("run"), (m, name))
                for f in c["files"]:
                    self.assertTrue((m.parent / f["from"]).is_file(), (m, name, f["from"]))

    def test_lists_first_and_writes_only_with_apply(self):
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            p = install_checks.plan(KIT, "backend.kotlin-spring-cqrs", "structcheck", {"BASE_PACKAGE": "com.acme.shop"})
            self.assertEqual(p["problems"], [])
            self.assertEqual([t for _, t, _ in p["files"]],
                             ["tools/strata/structcheck.py", "src/test/kotlin/com/acme/shop/architecture/StrataStructureTest.kt"])
            self.assertTrue(all(l.startswith("would write") for l in install_checks.install(project, p, apply=False)))
            self.assertFalse((project / "tools").exists())
            install_checks.install(project, p, apply=True)
            script = (project / "tools" / "strata" / "structcheck.py").read_text(encoding="utf-8")
            self.assertIn('ROOT_PKG = "com.acme.shop"', script); self.assertNotIn("{{", script)
            self.assertIn("package com.acme.shop.architecture", (project / "src/test/kotlin/com/acme/shop/architecture/StrataStructureTest.kt").read_text(encoding="utf-8"))
            self.assertTrue(all(l.startswith("same") for l in install_checks.install(project, p, apply=True)))

    def test_missing_value_and_unknown_choice_are_problems(self):
        self.assertIn("--set BASE_PACKAGE=", install_checks.plan(KIT, "backend.kotlin-spring-cqrs", None, {})["problems"][0])
        self.assertIn("unknown choice", install_checks.plan(KIT, "backend.kotlin-spring-cqrs", "nope", {})["problems"][0])
        self.assertIn("describes no check", install_checks.plan(KIT, "core.generic", None, {})["problems"][0])

    def test_the_rust_layer_check_names_a_wrong_direction(self):
        """service.rust: the single-crate check is installed by the kit and reports a use that goes the wrong way."""
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            p = install_checks.plan(KIT, "service.rust", None, {})
            self.assertEqual(p["problems"], [])
            install_checks.install(project, p, apply=True)
            check = project / "tools" / "strata" / "check_rust_layers.py"
            self.assertTrue(check.is_file()); self.assertTrue((project / "tests" / "strata_layers.rs").is_file())
            for rel, text in (("src/kit/money.rs", "pub fn add(a: i64, b: i64) -> i64 { a + b }\n"),
                              ("src/domain/order/mod.rs", "use crate::kit::money;\npub struct Order;\n"),
                              ("src/app/order/usecase.rs", "use crate::domain::order::Order; // crate::infra in a comment\n"),
                              ("src/infra/order.rs", "use crate::{domain::order::Order, kit};\n")):
                (project / rel).parent.mkdir(parents=True, exist_ok=True); (project / rel).write_text(text, encoding="utf-8")
            run = lambda: subprocess.run([sys.executable, str(check), str(project)], capture_output=True, text=True)
            ok = run(); self.assertEqual(ok.returncode, 0, ok.stdout)
            (project / "src/app/order/command.rs").write_text("use crate::infra::order;\n", encoding="utf-8")
            (project / "src/app/billing").mkdir(); (project / "src/app/billing/usecase.rs").write_text("use crate::app::order::usecase::Place;\n", encoding="utf-8")
            bad = run(); self.assertEqual(bad.returncode, 1, bad.stdout)
            self.assertIn("direction  app uses crate::infra::order", bad.stdout)
            self.assertIn("usecase-to-usecase  app::billing uses crate::app::order::usecase::Place", bad.stdout)

    def test_an_existing_file_with_other_content_is_kept(self):
        with tempfile.TemporaryDirectory() as d:
            project = Path(d); (project / ".golangci.yml").write_text("version: \"2\"\n", encoding="utf-8")
            p = install_checks.plan(KIT, "backend.go-service", None, {"MODULE": "example.com/shop"})
            self.assertEqual(p["problems"], [])
            self.assertIn("KEPT", install_checks.install(project, p, apply=True)[0])
            self.assertEqual((project / ".golangci.yml").read_text(encoding="utf-8"), "version: \"2\"\n")
            self.assertIn("example.com/shop/internal/dataservice", p["files"][0][2])

    def test_the_kotlin_structure_check_passes_a_layered_tree_and_names_a_violation(self):
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            install_checks.install(project, install_checks.plan(KIT, "backend.kotlin-spring-cqrs", "structcheck", {"BASE_PACKAGE": "com.acme.shop"}), apply=True)
            src = project / "src/main/kotlin/com/acme/shop"
            (src / "data/order").mkdir(parents=True); (src / "composite/order").mkdir(parents=True)
            (src / "data/order/Order.kt").write_text("package com.acme.shop.data.order\n\ninternal data class Order(val id: Long)\n", encoding="utf-8")   # DEC-2026-12-11-02: no Entity suffix
            (src / "data/order/OrderRepository.kt").write_text("package com.acme.shop.data.order\n\ninternal class OrderRepository\n", encoding="utf-8")
            (src / "data/order/OrderCommandService.kt").write_text("package com.acme.shop.data.order\n\nclass OrderCommandService(private val repo: OrderRepository)\n", encoding="utf-8")
            (src / "composite/order/OrderCommandCompositeService.kt").write_text(
                "package com.acme.shop.composite.order\n\nimport com.acme.shop.data.order.OrderCommandService\n\nclass OrderCommandCompositeService(private val orders: OrderCommandService)\n", encoding="utf-8")
            run = lambda: subprocess.run([sys.executable, "tools/strata/structcheck.py", "."], cwd=project, capture_output=True, text=True)
            ok = run(); self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            (src / "composite/order/OrderQueryCompositeService.kt").write_text(
                "package com.acme.shop.composite.order\n\nimport com.acme.shop.data.order.OrderRepository\n\nclass OrderQueryCompositeService(private val repo: OrderRepository)\n", encoding="utf-8")
            bad = run(); self.assertEqual(bad.returncode, 1, bad.stdout)
            self.assertIn("repository_access", bad.stdout)
            # one set per entity (DEC-2026-12-10-21): a service of a second stored thing without its own repository
            (src / "composite/order/OrderQueryCompositeService.kt").unlink()
            (src / "data/order/OrderLineQueryService.kt").write_text("package com.acme.shop.data.order\n\nclass OrderLineQueryService(private val repo: OrderRepository)\n", encoding="utf-8")
            unit = run(); self.assertEqual(unit.returncode, 1, unit.stdout)
            self.assertIn("entity_unit", unit.stdout); self.assertIn("OrderLineRepository", unit.stdout)
            # DEC-2026-12-11-01·02: a repository of a type the specification gives needs no class of its own — it names the type
            (src / "data/order/OrderLineQueryService.kt").unlink()
            (src / "data/order/ReceiptRepository.kt").write_text("package com.acme.shop.data.order\n\nimport com.acme.shop.contract.Receipt\n\nclass ReceiptRepository {\n    fun find(id: Long): Receipt? = null\n}\n", encoding="utf-8")
            given = run(); self.assertEqual(given.returncode, 0, given.stdout)
            (src / "data/order/ReceiptRepository.kt").write_text("package com.acme.shop.data.order\n\nclass ReceiptRepository {\n    fun find(id: Long): Any? = null\n}\n", encoding="utf-8")
            none = run(); self.assertEqual(none.returncode, 1, none.stdout); self.assertIn("ReceiptRepository", none.stdout)
            # 2026-12-11 review: an entity that is not a data class (a JPA entity is not) needs no role suffix either
            (src / "data/order/ReceiptRepository.kt").unlink()
            (src / "data/order/Order.kt").write_text("package com.acme.shop.data.order\n\ninternal class Order(var id: Long)\n", encoding="utf-8")
            plain = run(); self.assertEqual(plain.returncode, 0, plain.stdout)

    def test_the_nest_structure_check_passes_providers_from_the_container_and_names_hand_wiring(self):
        """Order 2026.12.13-03 task-03: the measured NestJS run that built every part with `new` at the bridge
        (lt2a, 0 providers) is what this check names; a run that took parts from the container passes."""
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            (project / "package.json").write_text('{"dependencies": {"@nestjs/core": "^10.0.0"}}\n', encoding="utf-8")
            install_checks.install(project, install_checks.plan(KIT, "backend.typescript-nest", "structcheck", {}), apply=True)
            self.assertTrue((project / "test/strata-structure.spec.ts").is_file())
            src = project / "src"; (src / "order/data").mkdir(parents=True); (src / "audit/data").mkdir(parents=True)
            (src / "order/data/order.repository.ts").write_text("import { Injectable } from '@nestjs/common';\n\n@Injectable()\nexport class OrderRepository {}\n", encoding="utf-8")
            (src / "order/order.module.ts").write_text("import { OrderRepository } from './data/order.repository';\nexport const p = [OrderRepository];\n", encoding="utf-8")
            (src / "bridge.ts").write_text("import { NestFactory } from '@nestjs/core';\nimport { OrderRepository } from './order/data/order.repository';\n"
                                           "export async function orders() { const c = await NestFactory.createApplicationContext(Object); return c.get(OrderRepository); }\n", encoding="utf-8")
            run = lambda: subprocess.run([sys.executable, "tools/strata/nestcheck.py", "."], cwd=project, capture_output=True, text=True)
            ok = run(); self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            (src / "bridge.ts").write_text("import { OrderRepository } from './order/data/order.repository';\nexport const orders = () => new OrderRepository();\n", encoding="utf-8")
            hand = run(); self.assertEqual(hand.returncode, 1, hand.stdout); self.assertIn("built_by_hand: bridge.ts", hand.stdout)
            (src / "bridge.ts").unlink()
            (src / "audit/data/entry-command.service.ts").write_text("import { OrderRepository } from '../../order/data/order.repository';\nexport class EntryCommandService {}\n", encoding="utf-8")
            bad = run(); self.assertEqual(bad.returncode, 1, bad.stdout)
            self.assertIn("not_injectable: audit/data/entry-command.service.ts", bad.stdout); self.assertIn("cross_domain_data", bad.stdout)
            # without Nest the two container rules do not apply; the import rules still do
            (project / "package.json").write_text("{}\n", encoding="utf-8")
            plain = run(); self.assertNotIn("not_injectable", plain.stdout); self.assertIn("cross_domain_data", plain.stdout)

    @unittest.skipUnless(shutil.which("go"), "needs the go toolchain")
    def test_the_go_rolefiles_check_runs_in_go_test_and_names_a_use_case_touching_a_store(self):
        """Order 2026.12.13-03 task-02: a project laid out in role files gets a check that go test runs, with no linter."""
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            (project / "go.mod").write_text("module shop\n\ngo 1.21\n", encoding="utf-8")
            install_checks.install(project, install_checks.plan(KIT, "backend.go-service", "structcheck-rolefiles", {"LEAF_PACKAGES": "internal/kit"}), apply=True)
            order = project / "internal/order"; order.mkdir(parents=True)
            (order / "store.go").write_text("package order\n\ntype Store struct{}\n\nfunc NewStore() *Store { return &Store{} }\n", encoding="utf-8")
            (order / "command.go").write_text("package order\n\ntype Command struct{ s *Store }\n", encoding="utf-8")
            (order / "usecase.go").write_text("package order\n\ntype Place struct{ c *Command }\n", encoding="utf-8")
            run = lambda: subprocess.run(["go", "test", "./tools/strata/structcheck/"], cwd=project, capture_output=True, text=True, env={**os.environ, "GOTOOLCHAIN": "local", "GOFLAGS": "-count=1"})
            ok = run(); self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            (order / "usecase.go").write_text("package order\n\ntype Place struct{ s *Store }\n", encoding="utf-8")
            bad = run(); self.assertNotEqual(bad.returncode, 0, bad.stdout); self.assertIn("store_access internal/order/usecase.go", bad.stdout)


class ConventionExampleTest(unittest.TestCase):
    """The code example kept beside the Kotlin convention (aside/convention-example.md, not injected since 2026-12-11)
    passes the profile's own structure check, and the injected convention carries no example (2026-12-11 review:
    the first example put result types in the service files and used a non-data entity class, and the check
    reported three naming violations on the convention's own example)."""

    def test_example_passes_structcheck(self):
        import re
        self.assertNotIn("```kotlin", (KIT / "profiles/backend.kotlin-spring-cqrs/convention.md").read_text(encoding="utf-8"))
        text = (KIT / "profiles/backend.kotlin-spring-cqrs/aside/convention-example.md").read_text(encoding="utf-8")
        block = re.search(r"### Example.*?```kotlin\n(.*?)```", text, re.S).group(1)
        parts = re.split(r"(?m)^// ([\w/]+\.kt) — [^\n]*\n", block)
        files = dict(zip(parts[1::2], parts[2::2]))
        self.assertIn("data/foo/Foo.kt", files); self.assertIn("composite/foo/FooCompositeService.kt", files)
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp); src = project / "src/main/kotlin/com/acme/app"
            # what the example's tree names and its code does not spell out
            files.update({"data/foo/FooBar.kt": "internal class FooBar(var label: String)\n",
                          "data/foo/FooBarRepository.kt": "internal interface FooBarRepository\n",
                          "data/foo/FooBarCommandService.kt": "class FooBarCommandService internal constructor(private val repository: FooBarRepository)\n",
                          "data/foo/FooBarQueryService.kt": "class FooBarQueryService internal constructor(private val repository: FooBarRepository)\n"})
            for rel, body in files.items():
                f = src / rel; f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("package com.acme.app." + ".".join(rel.split("/")[:-1]) + "\n\n" + body.strip() + "\n", encoding="utf-8")
            r = subprocess.run([sys.executable, str(KIT / "tools/install_checks.py"), str(project), "--profile", "backend.kotlin-spring-cqrs",
                                "--choice", "structcheck", "--set", "BASE_PACKAGE=com.acme.app", "--apply"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            c = subprocess.run([sys.executable, "tools/strata/structcheck.py", "."], cwd=project, capture_output=True, text=True)
            self.assertEqual(c.returncode, 0, c.stdout + c.stderr)


if __name__ == "__main__":
    unittest.main()
