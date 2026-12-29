import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tools.flow import git, install, prepare, verify, SKILL, SOURCES


class Acceptance(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_install_twice(self):
        self.assertEqual(install(self.root), "installed")
        self.assertEqual(install(self.root), "unchanged")
        self.assertTrue((self.root/".dsh/skills/project-flow/templates.md").is_file())

    def test_protect_local_edits(self):
        install(self.root)
        f = self.root/".dsh/skills/project-flow/SKILL.md"
        f.write_text("mine")
        with self.assertRaises(ValueError):
            install(self.root)
        self.assertEqual(f.read_text(),"mine")

    def test_missing_project(self):
        with self.assertRaises(ValueError):
            install(self.root/"missing")

    def test_discovery(self):
        s = (SKILL/"SKILL.md").read_text(encoding="utf8")
        for token in ["name: project-flow","description:","真实","回归","templates.md"]:
            self.assertIn(token,s)

    def test_related_skills(self):
        matt = SOURCES["matt"][2]
        pstack = SOURCES["pstack"][2]
        self.assertTrue({"grill-with-docs", "grilling", "domain-modeling",
                         "tdd", "codebase-design"}.issubset(matt))
        self.assertTrue({"architect", "arena", "create-verification-skill",
                         "maintain-verification-skill"}.issubset(pstack))
        for names in (matt, pstack):
            self.assertEqual(len(set(names)), len(names))

    def test_synthetic_upstreams(self):
        repo = self.root/"fixture"
        git("init","-q",str(repo))
        (repo/"LICENSE").write_text("Synthetic test files only")
        for rel in ["skills/engineering","pstack/skills"]:
            p=repo/rel/"sample"
            p.mkdir(parents=True)
            (p/"SKILL.md").write_text(rel)
        git("add",".",cwd=repo)
        git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-qm","sample",cwd=repo)
        cache=self.root/"cache"
        for key,rel in [("matt","skills"),("pstack","pstack/skills")]:
            src=(str(repo),rel,("sample",))
            prepare(key,src,cache)
            self.assertEqual(prepare(key,src,cache),"verified")
            file=cache/key/".dsh/skills/sample/SKILL.md"
            self.assertIn(rel,file.read_text())
            file.write_text("changed")
            with self.assertRaises(ValueError):
                verify(cache/key,src)
        with self.assertRaises(ValueError):
            prepare("missing",(str(repo),"skills",("missing",)),cache)
        self.assertFalse((cache/"missing").exists())
