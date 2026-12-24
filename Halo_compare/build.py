from pathlib import Path
p=Path(__file__).parent
s=(p.parent/'GAA_Halo.in').read_bytes().decode('utf8','ignore')
s='go athena'+s.split('go athena')[1].split('# Optional plots')[0]
s='\n'.join(x for x in s.splitlines() if x and not x.startswith('#'))
a=(p.parent/'GAA_IdVg_1V.in').read_text().split('quit')[0]
s+='\n'+a
for high in [False,True]:
    s+='\n'+a.split('log outf')[0].replace('solve vdrain=0.10 vstep=0.05 vfinal=1.0 name=drain','' if not high else 'solve vdrain=0.10 vstep=0.05 vfinal=1.0 name=drain')
    s+='log outf=xj_cv_'+('1V' if high else '005V')+'_1MHz.log\nsolve vgate=0 vstep=0.025 vfinal=1 name=gate ac freq=1e6\nlog off\n'
s+='log outf=xj_cf_1V.log\nsolve vgate=1 ac freq=1e6 fstep=1.2589254 mult.f nfsteps=70\nlog off\nquit\n'
for name,pre in [('NoHalo','nh'),('Halo','ref')]:
    t=s.replace('xj_',pre+'_').replace('_05_halo','_05_source')
    if pre=='nh': t=t.replace('implant boron dose=6e13 energy=6 tilt=0 rotation=0 gauss','# No source Halo. Substrate boron and source As retained.')
    (p/('GAA_'+name+'.in')).write_text('# '+name+' matched comparison\n'+t,encoding='ascii')
