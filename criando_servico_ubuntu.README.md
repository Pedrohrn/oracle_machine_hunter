# para criar um serviço no ubuntu com systemd

# navegue até a pasta dos serviços, com o comando:

```bash
cd /etc/systemd/system
```
---

# crie o arquivo do serviço

```bash
sudo nano nome_do_servico.service
```
# pode usar outros editores de texto, como por exemplo o visual studio code, com o comando code

---

# adicione o conteudo da configuração do serviço no arquivo

```ini
[Unit]
Description=Descrição do serviço
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=seu_usuario_aqui
Group=seu_usuario_aqui
WorkingDirectory=/seu_caminho_aqui
ExecStart=/usr/bin/python3 -u /seu_caminho_aqui/seu_script.py
Restart=always
RestartSec=10
StandardOutput=append:/seu_caminho_aqui/seu_log.log
StandardError=append:/seu_caminho_aqui/seu_log.log

[Install]
WantedBy=multi-user.target
```

---

```ini
StandardOutput=append:/seu_caminho_aqui/seu_log.log
```
e

```ini
StandardError=append:/seu_caminho_aqui/seu_log.log
```

servem pra adicionar as mensagens de erro a um arquivo de log pra voce acompanhar o processo

---

### seção `[Install]`

```ini
[Install]
```

Define como o serviço será integrado ao processo de inicialização do sistema.

```ini
WantedBy=multi-user.target
```

Indica que o serviço deverá ser iniciado automaticamente durante a inicialização normal do Ubuntu.

---

## salvar o arquivo

# No Nano:

# pressione `Ctrl + X`
# pressione `Y`
# pressione `Enter`

---

## atualizar os serviços do systemd

quando criar o arquivo ou sempre que alterar o conteudo do arquivo `.service` execute:

```bash
sudo systemctl daemon-reload
```

pra recarregar as alteracoes feitas

---

## iniciar o serviço

```bash
sudo systemctl start nome_do_servico.service
```
---

## reiniciar o serviço


```bash
sudo systemctl restart nome_do_servico.service
```

---

## verificar se o serviço está em execução

```bash
sudo systemctl status nome_do_servico.service
```

este comando exibe informações como:

- se o serviço está em execução;
- há quanto tempo ele foi iniciado;
- mensagens recentes de erro;
- uso de memória e processamento

---

## acompanhar o arquivo de log

se tiver configurado um arquivo de log:

```bash
tail -f /seu_caminho_aqui/seu_log.log
```
