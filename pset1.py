# IDENTIFICAÇÃO DO ESTUDANTE:
# Preencha seus dados e leia a declaração de honestidade abaixo. NÃO APAGUE
# nenhuma linha deste comentário de seu código!
#
#    Nome completo: Stefano Silvestri e Estevão da Silva Florencio
#    Matrícula: 202311554   |    202308655
#    Turma: CC6N
#    Email: stefano_besouro@hotmail.com  |  estevaoflorencio2@gmail.com
#
# DECLARAÇÃO DE HONESTIDADE ACADÊMICA:
# Eu afirmo que o código abaixo foi de minha autoria. Também afirmo que não
# pratiquei nenhuma forma de "cola" ou "plágio" na elaboração do programa,
# e que não violei nenhuma das normas de integridade acadêmica da disciplina.
# Estou ciente de que todo código enviado será verificado automaticamente
# contra plágio e que caso eu tenha praticado qualquer atividade proibida
# conforme as normas da disciplina, estou sujeito à penalidades conforme
# definidas pelo professor da disciplina e/ou instituição.

"""
Trabalho feito em Dupla - Stefano Silvestri e Estevão da Silva Florencio
"""

# Imports permitidos (não utilize nenhum outro import!):
import sys
import math
import base64
import tkinter
from io import BytesIO
from PIL import Image as PILImage


# Classe Imagem:
class Imagem:
    def __init__(self, largura, altura, pixels):
        self.largura = largura
        self.altura = altura
        self.pixels = pixels

    def get_pixel(self, x, y):
        return self.pixels[y * self.largura + x]    # Utilizando indexação linear correta -> Tranformando 2D em 1D (matematica de achatamento de matriz)

    def pegar_pixel_extendido(self, x, y):
        """Retorna o pixel (x,y) tratando bordas com extensão"""
        if x < 0:   #se X for menor que 0, retorna 0 a ideia é repetir o pixel mais próximo
            x = 0
        elif x >= self.largura: #se X for maior que a largura da imagem então ele retorna a (largura - 1) (ultimo pixel valido)
            x = self.largura - 1

        if y < 0:   #se Y for menor que 0, retorna 0 a ideia é repetir o pixel mais próximo
            y = 0
        elif y >= self.altura: #se Y for maior que a altura da imagem então ele retorna a (altura - 1) (ultimo pixel valido)
            y = self.altura - 1

        return self.get_pixel(x, y)

    def aplicar_kernel(self, kernel):
        """
        Aplica uma convolução (Roda matriz em 180º) na imagem usando o kernel fornecido.
        Retorna uma nova imagem filtrada.
        """
        resultado = Imagem.nova(self.largura, self.altura)
        desvio = len(kernel) // 2  # Define o centro do kernel -> Valor do centro até a borda

        for y in range(self.altura):        # Linhas 64 & 65 Aplicam o kernel em cada pixel da imagem
            for x in range(self.largura):
                valor = 0   # Acumulador para o valor final do pixel (resultado da convolução)
                for i, linha in enumerate(kernel):  # i é o índice da linha (Y do kernel) -> percorre cada linha do kernel
                    for j, valor_kernel in enumerate(linha):    # j é o índice da coluna (X do kernel) -> percorre cada coluna do kernel
                        xi = x - j + desvio #Pixel vizinhoX = x do pixel atual - coluna kernel + desvio central
                        yi = y - i + desvio #Pixel vizinhoY = y do pixel atual - linha do kernel + desvio central
                        pixel = self.pegar_pixel_extendido(xi, yi) #Garante que caso os valores xi e yi saiam da imagem, o pixel mais próximo seja usado.
                        valor += pixel * valor_kernel #Soma ponderada do valor do pixel pelo valor do kernel

                # Limita valor entre 0 e 255 onde 0 é a menor intensidade e 255 a maior
                valor = max(0, min(255, round(valor)))
                resultado.set_pixel(x, y, valor)

        return resultado
    
    def set_pixel(self, x, y, c):
        self.pixels[y * self.largura + x] = c

    def aplicar_por_pixel(self, func):
        resultado = Imagem.nova(self.largura, self.altura)  # A ordem de largura e altura estavam trocados
        for y in range(self.altura):    #Linha 85 & 86 percorre a imagem aplicando a função
            for x in range(self.largura):
                cor = self.get_pixel(x, y)  #Retorna o valor do pixel
                nova_cor = func(cor)    #Aplica a func no pixel
                resultado.set_pixel(x, y, nova_cor) #As coordenadas estavam trocadas (y, x) -> Retorna o novo valor do pixel
        return resultado

    def invertida(self):
        return self.aplicar_por_pixel(lambda c: 255 - c)     #Quando era 256 - c o valor de C Poderia ser 0

    def borrada(self, n):
        """
        Aplica desfoque (box blur) na imagem usando um kernel n x n.
        Quanto maior n, mais borrada a imagem fica.
        """

        if n % 2 == 0:
            raise ValueError("O tamanho do kernel deve ser ímpar.")

        # Cria kernel de desfoque: todos os valores iguais, soma = 1
        valor_kernel = 1 / (n * n)
        kernel = [[valor_kernel for _ in range(n)] for _ in range(n)]

        # Aplica o kernel usando convolução
        return self.aplicar_kernel(kernel)



    def focada(self, n):
        """
        Aplica nitidez na imagem usando um kernel n x n.
        Quanto maior n, mais intensa a nitidez.
        """
        if n % 2 == 0:
            raise ValueError("O tamanho do kernel deve ser ímpar.")

        # Kernel de nitidez
        # Todos os vizinhos recebem -1/(n*n), o centro recebe 2 - (-1*(n*n-1)/(n*n)) = 2 - soma dos vizinhos
        kernel = [[-1/(n*n) for _ in range(n)] for _ in range(n)]
        kernel[n//2][n//2] = 1 + (1/(n*n)) * (n*n - 1)  # central mais forte

        return self.aplicar_kernel(kernel)

    def correlacionar(self, kernel):
        """
        Aplica correlação (Mantém a matriz na forma normal)com o kernel fornecido, SEM cortar valores intermediários.
        Retorna uma nova imagem com valores brutos (podem estar fora de [0,255]).
        """
        resultado = Imagem.nova(self.largura, self.altura)
        desvio = len(kernel) // 2

        for y in range(self.altura):
            for x in range(self.largura):
                soma = 0    # Acumulador para o valor final do pixel (resultado da correlação)
                for i, linha in enumerate(kernel):
                    for j, valor_kernel in enumerate(linha):
                        xi = x + j - desvio     # LiNHA  141 & 142 Calculam as coordenadas do pixel vizinho correspondente
                        yi = y + i - desvio 
                        soma += self.pegar_pixel_extendido(xi, yi) * valor_kernel     # Multiplica o pixel pelo valor do kernel e soma ao acumulador
                resultado.set_pixel(x, y, soma)     # Define o novo valor calculado no pixel de saída (sem limitar o intervalo)
        return resultado




    def bordas(self):
        """
        Aplica detecção de bordas usando o operador Sobel.
        Cada pixel da saída é:
        round( sqrt(Ox^2 + Oy^2) ), cortado para [0, 255].
        """
        Kx = [
            [-1, 0, 1],
            [-2, 0, 2],
            [-1, 0, 1]
        ]
        Ky = [
            [-1, -2, -1],
            [0, 0, 0],
            [1, 2, 1]
        ]

        # Usa a função de convolução já implementada
        Ox = self.correlacionar(Kx) #Criar um "mapa" de gradiente de onde tem borda vertical
        Oy = self.correlacionar(Ky) #Criar um "mapa" de gradiente de onde tem borda horizontal

        resultado = Imagem.nova(self.largura, self.altura)
        for y in range(self.altura):    #Linhas 172 e 173 é feita pra percorrer todos os pixels da imagem
            for x in range(self.largura):
                gx = Ox.get_pixel(x, y) # Calcula a intensidade da borda vertical
                gy = Oy.get_pixel(x, y) # Calcula a intensidade da borda horizontal
                val = round(math.sqrt(gx ** 2 + gy ** 2)) # Juntamos os dois valores para descobrir a intensidade total da borda
                val = max(0, min(255, val)) # Limita o valor entre 0 e 255
                resultado.set_pixel(x, y, val)  #"pintamos" o pixel na imagem de resultado com o valor calculado

        return resultado
    

    def SeamCarving(self, nova_largura):
        """
        Reduz a largura da imagem para nova_largura usando o algoritmo de Seam Carving.
        """
        if nova_largura >= self.largura:    #Se a largura for maior que a imagem natural ele lança um erro
            raise ValueError("A nova largura deve ser menor que a largura atual.")

        imagem_atual = self

        while imagem_atual.largura > nova_largura:  #Enquanto a largura da imagem atual for maior que a nova largura desejada, o loop continua
            # Passo 1: Calcular mapa de energia (usando detecção de bordas -> Algoritmo de Sobel)
            energia = imagem_atual.bordas()

            # Passo 2: Encontrar o caminho de custo minimo de cima para baixo (Caminho normalmente chamado de seam (em portugues "costura"))
            altura = imagem_atual.altura    #Guarda a altura da imagem atual
            largura = imagem_atual.largura  #Guarda a largura da imagem atual
            custo = [[0] * largura for _ in range(altura)]  # Matriz para armazenar o custo acumulado - de cada pixel
            caminho = [[0] * largura for _ in range(altura)]    # Matriz para armazenar o caminho do seam - Pra saber de onde veio o menor custo

            for x in range(largura):
                custo[0][x] = energia.get_pixel(x, 0) # Inicializa a primeira linha do custo com os valores de energia da primeira linha (Valores base)

            for y in range(1, altura):                          # Percorre cada linha da imagem a partir da segunda (Porque a primeira já foi inicializada)
                for x in range(largura):                        # Percorre cada coluna da linha atual (Da esquerda pra direita)
                    min_custo = custo[y-1][x]                   # Começa assumindo que o menor custo vem do pixel diretamente acima (O do meio)
                    min_x = x                                   # Guarda a posição X do pixel de onde veio o menor custo
                    if x > 0 and custo[y-1][x-1] < min_custo:   # Se o pixel da esquerda for menor que o custo atual
                        min_custo = custo[y-1][x-1]             # Então atualiza o menor custo
                        min_x = x - 1                           # Atualiza a posição X do pixel de onde veio o menor custo(no caso o da esquerda)
                    if x < largura - 1 and custo[y-1][x+1] < min_custo: # Se o pixel da direita for menor que o custo atual
                        min_custo = custo[y-1][x+1]             # Então atualiza o menor custo
                        min_x = x + 1                           # Atualiza a posição X do pixel de onde veio o menor custo(no caso o da direita)
                    custo[y][x] = energia.get_pixel(x, y) + min_custo   # Atualiza o custo acumulado do pixel atual somando a energia atual com o menor custo encontrado
                    caminho[y][x] = min_x                       # Armazena a posição X do pixel de onde veio o menor custo

            # Encontrar o final da costura (seam) de menor custo
            min_custo_total = custo[altura-1][0]            # Começa assumindo que o menor custo total é o do primeiro pixel da última linha(x=0)
            ultima_costura_x = 0                            # Guarda a posição X do final da costura de menor custo
            for x in range(1, largura):                     # Percorre a última linha para encontrar o pixel com o menor custo total
                if custo[altura-1][x] < min_custo_total:    # Se encontrar um custo menor
                    min_custo_total = custo[altura-1][x]    # Atualiza o menor custo total
                    ultima_costura_x = x                    # Atualiza a posição X do final da costura de menor custo

            # Reconstruir o caminho da costura
            costura = [0] * altura                       # Cria uma lista para armazenar a posição X da costura em cada linha
            costura[altura-1] = ultima_costura_x         # Define o final da costura na última linha (Valor que acabamos de encontrar na linha 224)
            for y in range(altura-2, -1, -1):            # Percorre de baixo para cima para reconstruir o caminho da costura
                costura[y] = caminho[y+1][costura[y+1]]  # Usa a matriz de caminho para encontrar de onde veio o pixel atual

            # Passo 3: Remover a costura da imagem atual
            nova_imagem = Imagem.nova(largura - 1, altura)  # Cria uma nova imagem com largura reduzida em 1
            for y in range(altura):                         # Percorre cada linha da imagem
                nova_x = 0                                  # Índice para a nova imagem
                for x in range(largura):                    # Percorre cada coluna da linha atual
                    if x != costura[y]:                     # Se o pixel atual não faz parte da costura
                        pixel = imagem_atual.get_pixel(x, y)    # Pega o pixel da imagem atual
                        nova_imagem.set_pixel(nova_x, y, pixel) # Copia o pixel para a nova imagem
                        nova_x += 1                         # Incrementa o índice da nova imagem

            imagem_atual = nova_imagem  # Atualiza a imagem para a próxima iteração do loop
            
        return imagem_atual # Retorna a imagem final reduzida






    # Abaixo deste ponto estão utilitários para carregar, salvar e mostrar
    # as imagens, bem como para a realização de testes. Você deve ler as funções
    # abaixo para entendê-las e verificar como funcionam, mas você não deve
    # alterar nada abaixo deste comentário.
    #
    # ATENÇÃO: NÃO ALTERE NADA A PARTIR DESTE PONTO!!! Você pode, no final
    # deste arquivo, acrescentar códigos dentro da condicional
    #
    #                 if __name__ == '__main__'
    #
    # para executar testes e experiências enquanto você estiver executando o
    # arquivo diretamente, mas que não serão executados quando este arquivo
    # for importado pela suíte de teste e avaliação.
    def __eq__(self, other):
        return all(getattr(self, i) == getattr(other, i)
                   for i in ('altura', 'largura', 'pixels'))

    def __repr__(self):
        return "Imagem(%s, %s, %s)" % (self.largura, self.altura, self.pixels)

    @classmethod
    def carregar(cls, nome_arquivo):
        """
        Carrega uma imagem do arquivo fornecido e retorna uma instância dessa
        classe representando essa imagem. Também realiza a conversão para tons
        de cinza.

        Invocado como, por exemplo:
           i = Imagem.carregar('test_images/cat.png')
        """
        with open(nome_arquivo, 'rb') as guia_para_imagem:
            img = PILImage.open(guia_para_imagem)
            img_data = img.getdata()
            if img.mode.startswith('RGB'):
                pixels = [round(.299 * p[0] + .587 * p[1] + .114 * p[2]) for p in img_data]
            elif img.mode == 'LA':
                pixels = [p[0] for p in img_data]
            elif img.mode == 'L':
                pixels = list(img_data)
            else:
                raise ValueError('Modo de imagem não suportado: %r' % img.mode)
            l, a = img.size
            return cls(l, a, pixels)

    @classmethod
    def nova(cls, largura, altura):
        """
        Cria imagens em branco (tudo 0) com a altura e largura fornecidas.

        Invocado como, por exemplo:
            i = Imagem.nova(640, 480)
        """
        return cls(largura, altura, [0 for i in range(largura * altura)])

    def salvar(self, nome_arquivo, modo='PNG'):
        """
        Salva a imagem fornecida no disco ou em um objeto semelhante a um arquivo.
        Se o nome_arquivo for fornecido como uma string, o tipo de arquivo será
        inferido a partir do nome fornecido. Se nome_arquivo for fornecido como
        um objeto semelhante a um arquivo, o tipo de arquivo será determinado
        pelo parâmetro 'modo'.
        """
        saida = PILImage.new(mode='L', size=(self.largura, self.altura))
        saida.putdata(self.pixels)
        if isinstance(nome_arquivo, str):
            saida.save(nome_arquivo)
        else:
            saida.save(nome_arquivo, modo)
        saida.close()

    def gif_data(self):
        """
        Retorna uma string codificada em base 64, contendo a imagem
        fornecida, como uma imagem GIF.

        Função utilitária para tornar show_image um pouco mais limpo.
        """
        buffer = BytesIO()
        self.salvar(buffer, modo='GIF')
        return base64.b64encode(buffer.getvalue())

    def mostrar(self):
        """
        Mostra uma imagem em uma nova janela Tk.
        """
        global WINDOWS_OPENED
        if tk_root is None:
            # Se Tk não foi inicializado corretamente, não faz mais nada.
            return
        WINDOWS_OPENED = True
        toplevel = tkinter.Toplevel()
        # O highlightthickness=0 é um hack para evitar que o redimensionamento da janela
        # dispare outro evento de redimensionamento (causando um loop infinito de
        # redimensionamento). Para maiores informações, ver:
        # https://stackoverflow.com/questions/22838255/tkinter-canvas-resizing-automatically
        tela = tkinter.Canvas(toplevel, height=self.altura,
                              width=self.largura, highlightthickness=0)
        tela.pack()
        tela.img = tkinter.PhotoImage(data=self.gif_data())
        tela.create_image(0, 0, image=tela.img, anchor=tkinter.NW)

        def ao_redimensionar(event):
            # Lida com o redimensionamento da imagem quando a tela é redimensionada.
            # O procedimento é:
            #  * converter para uma imagem PIL
            #  * redimensionar aquela imagem
            #  * obter os dados GIF codificados em base 64 (base64-encoded GIF data)
            #    a partir da imagem redimensionada
            #  * colocar isso em um label tkinter
            #  * mostrar a imagem na tela
            nova_imagem = PILImage.new(mode='L', size=(self.largura, self.altura))
            nova_imagem.putdata(self.pixels)
            nova_imagem = nova_imagem.resize((event.width, event.height), PILImage.NEAREST)
            buffer = BytesIO()
            nova_imagem.save(buffer, 'GIF')
            tela.img = tkinter.PhotoImage(data=base64.b64encode(buffer.getvalue()))
            tela.configure(height=event.height, width=event.width)
            tela.create_image(0, 0, image=tela.img, anchor=tkinter.NW)

        # Por fim, faz o bind da função para que ela seja chamada quando a tela
        # for redimensionada:
        tela.bind('<Configure>', ao_redimensionar)
        toplevel.bind('<Configure>', lambda e: tela.configure(height=e.height, width=e.width))

        # Quando a tela é fechada, o programa deve parar
        toplevel.protocol('WM_DELETE_WINDOW', tk_root.destroy)


# Não altere o comentário abaixo:
# noinspection PyBroadException
try:
    tk_root = tkinter.Tk()
    tk_root.withdraw()
    tcl = tkinter.Tcl()


    def refaz_apos():
        tcl.after(500, refaz_apos)


    tcl.after(500, refaz_apos)
except:
    tk_root = None

WINDOWS_OPENED = False

if __name__ == '__main__':

    # O código neste bloco só será executado quando você executar
    # explicitamente seu script e não quando os testes estiverem
    # sendo executados. Este é um bom lugar para gerar imagens, etc.
    pass

    # O código a seguir fará com que as janelas de Imagem.mostrar
    # sejam exibidas corretamente, quer estejamos executando
    # interativamente ou não:
    if WINDOWS_OPENED and not sys.flags.interactive:
        tk_root.mainloop()
