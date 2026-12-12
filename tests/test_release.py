import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase, main, mock

src=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(src))
import gpu, manager, updater

class Devices(TestCase):
    def devices(self,*names,build=26200):
        entries=[dict(Name=n,DriverVersion='32.0.1.2',ConfigManagerErrorCode=0)for n in names]
        return gpu.candidates(entries,build,manager.HW)

    def test_matrix(self):
        for n,arch in [('7900 XT','1100'),('7800 XT','1101'),('7600','1102'),('9060 XT','1200'),('9070 XT','1201')]:
            self.assertEqual(self.devices('AMD Radeon RX '+n)[0][0],'rocm-gfx'+arch)
            self.assertIn('rocm-gfx'+arch,manager.RUNTIME['variants'])

    def test_driver(self):
        self.assertEqual(gpu.candidates([dict(Name='AMD Radeon RX 9070')],26200,manager.HW),[])
        self.assertEqual(self.devices('AMD Radeon RX 9070',build=26100),[])
        self.assertEqual(self.devices('AMD Radeon RX 5700 XT','unknown'),[])

    def test_priority(self):
        names=['Intel(R) UHD Graphics','AMD Radeon RX 9070 XT','NVIDIA GeForce RTX 4070 Ti SUPER']
        self.assertEqual([b for b,n in self.devices(*names)],['cu130','rocm-gfx1201','cu126','xpu'])

    def test_device_identity(self):
        d='AMD Radeon RX 9070 XT'
        self.assertTrue(gpu.match('rocm-gfx1201',d,'gfx1201:sramecc-',d,None,'7'))
        for args in [('gfx1100',d,None,'7'),('gfx1201','wrong',None,'7'),('gfx1201',d,'13.0',None)]:
            self.assertFalse(gpu.match('rocm-gfx1201',d,*args))

class Recovery(TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=r=Path(temp.name).resolve()
        self.stage=s=r/'test'
        s.mkdir()
        self.state=st=r/'state'
        st.mkdir()
        self.runmock=mock.patch.multiple(updater,ROOT=r,SOURCE=s,STATE=st,INDEX=st/'deployment.json',ACTIVE=st/'transaction.json')
        self.runmock.start()
        self.addCleanup(self.runmock.stop)
        for n in ['a','b']:
            (r/n).write_bytes(b'before')
            (s/n).write_bytes(b'after')
        self.delta=[(n,updater.stamp(r/n),updater.stamp(s/n),s/n) for n in ['a','b']]

    def test_interruption(self):
        fn=updater.replace
        def fail_once(p,s):
            if p.name=='b':
                raise OSError('simulated lock')
            fn(p,s)
        with mock.patch.object(updater,'replace',fail_once):
            with self.assertRaises(OSError):updater.commit(self.delta)
        self.assertEqual((self.root/'a').read_bytes(),b'before')
        self.assertFalse(updater.ACTIVE.exists())

    def test_process_death(self):
        updater.commit(self.delta)
        journal=next((self.root/'backups').iterdir())
        updater.write(updater.ACTIVE,journal.name)
        updater.recover()
        self.assertTrue(all((self.root/n).read_bytes()==b'before'for n in ['a','b']))

    def test_conflict_and_fork_switch(self):
        r,s=self.root,self.stage
        (r/'forge').mkdir()
        old=r/'forge/a.js'
        old.write_bytes(b'before')
        updater.write(s/'legacy.json',{})
        updater.write(s/'setup-files.json',{})
        updater.write(s/'files.json',{'a.js':self.delta[0][2]})
        updater.write(updater.INDEX,{'repos':[{'url':'https://example.invalid/old'}],'files':{'forge/a.js':self.delta[0][1]}})
        plan,_=updater.plan(s)
        self.assertIn('forge/a.js',[p[0]for p in plan])
        old.write_bytes(b'user')
        with self.assertRaises(RuntimeError):updater.plan(s)
        self.assertEqual(old.read_bytes(),b'user')

    def test_undo_without_version_change(self):
        updater.commit(self.delta)
        updater.rollback()
        self.assertEqual((self.root/'a').read_bytes(),b'before')
        self.assertEqual((self.root/'b').read_bytes(),b'before')

    def test_dictionary(self):
        n='extensions/sample/tags/public.csv'
        p=self.root/'forge'/n
        p.parent.mkdir(parents=True)
        p.write_bytes(b'before')
        updater.write(self.stage/'setup-files.json',{})
        updater.write(self.stage/'files.json',{n:self.delta[0][2]})
        updater.write(self.stage/'legacy.json',{})
        updater.write(updater.INDEX,{'files':{'forge/'+n:self.delta[0][1]}})
        self.assertIn('forge/'+n,[r[0] for r in updater.plan(self.stage)[0]])
        p.write_bytes(b'user data')
        changes,owned=updater.plan(self.stage)
        self.assertNotIn('forge/'+n,owned)
        self.assertNotIn('forge/'+n,[r[0] for r in changes])

    def test_path(self):
        for n in ['../a',r'..\a','C:/a','/a','file:ads']:
            with self.assertRaises(ValueError):updater.safe(self.root,n)

if __name__=='__main__':
    main()

