# voce pode rodar o script abaixo com
# python3 nome_que_salvou_o_script.py

# mas isso só vai deixar o script ativo na sua sessão atual
# para manter o script rodando sempre que voce ligar/reiniciar o pc, crie um serviço e o inicie com o comando:
# sudo systemctl start meu_servico.service # machine_hunter.service

# atualizar os servicos daemon
# sudo systemctl daemon-reload

# atualizar o servico do script - ao atualizar o arquivo
# sudo systemctl restart meu_servico.service # machine_hunter.service

import oci
import time
import subprocess # pra enviar a notificaçao de sucesso pelo ubuntu
from datetime import datetime

# aqui voce configura com as variaveis obtidas na sua própria conta oracle
# verifique a documentacao para preencher
COMPARTMENT_ID = "seu_compartment_id_aqui"
SUBNET_ID = "seu_subnet_id_aqui"
IMAGE_ID = "sua_image_id_aqui"
SSH_PUBLIC_KEY = open("seu_caminho_aqui").read() # caminho do arquivo ssh/ .pem
AD = "seu_ad_aqui"

# melhor intervalo possível pra ficar o maior tempo disparando a requisiçao, sem tomar timeout
# voce pode rodar em intervalos alternativos, mas lembre-se:
# menor tempo = maior a chance de tomar block da oracle
# maior tempo = menor o número de tentativas de criaçao de instancia = menor chance de conseguir a instancia
MELHOR_INTERVALO_SEGUNDOS = 36

SHAPES = [
    {"name": "Ampere 2x12", "ocpus": 2, "memory": 12},  # máximo possível disponível de maneira gratuita
    {"name": "Ampere 1x6", "ocpus": 1, "memory": 6}     # mais robusto possível gratuito
]

UBUNTU_USER_NAME = "pedro"

# só é usado quando e se tiver sucesso em instanciar o servidor
def send_ubuntu_notification(title, message):
    try:
        # envia o comando notify-send para a sessão desktop do usuário pedro - id 1000 é padrão do ubuntu
        cmd = (
            "sudo -u '{UBUNTU_USER_NAME}' DISPLAY=:0 "
            "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus "
            f"notify-send -u critical -i 'network-server' '{title}' '{message}'"
        )
        subprocess.run(cmd, shell=True)
    except Exception as e:
        print(f"Não foi possível enviar a notificação para o Ubuntu: {e}")

def hunt():
    config = oci.config.from_file()
    compute_client = oci.core.ComputeClient(config)

    print(f"[{datetime.now().strftime('%d/%m/%y %H:%M:%S')}] machine_hunter iniciado (Frequência: {MELHOR_INTERVALO_SEGUNDOS}s)")

    while True:
        for shape in SHAPES:
            display_name = f"Portfolio-{shape['ocpus']}x{shape['memory']}-PAYG"

            # parametros para criar a instancia,
            # veja as docs da oracle para mais informacoes de como preencher corretamente
            launch_details = oci.core.models.LaunchInstanceDetails(
                display_name=display_name,
                compartment_id=COMPARTMENT_ID,
                availability_domain=AD,
                shape='VM.Standard.A1.Flex',
                shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(
                    ocpus=shape['ocpus'],
                    memory_in_gbs=shape['memory']
                ),
                source_details=oci.core.models.InstanceSourceViaImageDetails(image_id=IMAGE_ID),
                create_vnic_details=oci.core.models.CreateVnicDetails(
                    subnet_id=SUBNET_ID,
                    assign_public_ip=True
                ),
                metadata={
                    "ssh_authorized_keys": SSH_PUBLIC_KEY
                }
            )

            try:
                response = compute_client.launch_instance(launch_details)
                if response.status == 200:
                    sucesso_msg = f"Instância {display_name} criada com sucesso!"
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] SUCESSO! {sucesso_msg}")

                    # quando obter sucesso, vai disparar a notificaçao para o ubuntu
                    send_ubuntu_notification("Oracle Cloud", sucesso_msg)
                    return

            except oci.exceptions.ServiceError as e:
                if e.status == 429:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Rate Limit detectado! Pausa de segurança de 5 min...")
                    time.sleep(300)
                    break
                elif "capacity" in e.message.lower():
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] {shape['name']}: Sem estoque.")
                else:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Erro: {e.code} - {e.message[:500]}...")

            except Exception as e:
                print(f"Erro inesperado: {e}")

            # timeoutzinho pra nao tomar block da oracle por excesso de requisiçoes
            time.sleep(MELHOR_INTERVALO_SEGUNDOS)

if __name__ == "__main__":
    hunt()
