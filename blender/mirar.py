import sys, re, subprocess
sys.path.insert(0, '/opt/fabrica-youtube/app/herramientas'); import manos
log = open(sys.argv[1]).read(); iid = int(re.findall(r'máquina (\d+) contesta', log)[-1])
m = manos._instancia(iid); d = [str(m['public_ipaddr']).strip(), int(m['ports']['22/tcp'][0]['HostPort'])]
subprocess.run(manos._ssh(d) + ["grep -aE 'PASO|DISPOSITIVOS|TANQUE|RUEDAS|CADENA|CIELO|Error|Traceback|line ' /trabajo/salida/blender.log | tail -25 | cut -c1-200; nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader; ls /trabajo/salida"])
