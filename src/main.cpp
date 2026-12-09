
#include <Arduino.h>

// ==========================================
// PINOS
// ==========================================

const int trigPin = 9;
const int echoPin = 10;
const int dpPin = 4;

const int segmentos[] = {12, 13, 7, 6, 5, 11, 8};

const int linhas[] = {A0, A1, 2, 3};
const int colunas[] = {A2, A3, A4, A5};

// ==========================================
// CONFIGURACOES
// ==========================================

const unsigned long INTERVALO_SENSOR = 60;
const unsigned long INTERVALO_TECLADO = 3;
const unsigned long DEBOUNCE = 25;
const unsigned long TOQUE_LONGO = 2000;

// ==========================================
// DISPLAY DE SETE SEGMENTOS
// ==========================================

// Ordem: A, B, C, D, E, F, G

const byte letras[7][7] = {
    {1,1,1,0,1,1,1}, // A
    {0,0,1,1,1,1,1}, // B
    {1,0,0,1,1,1,0}, // C
    {0,1,1,1,1,0,1}, // D
    {1,0,0,1,1,1,1}, // E
    {1,0,0,0,1,1,1}, // F
    {1,0,1,1,1,1,0}  // G
};

const byte numeros[10][7] = {
    {1,1,1,1,1,1,0}, // 0
    {0,1,1,0,0,0,0}, // 1
    {1,1,0,1,1,0,1}, // 2
    {1,1,1,1,0,0,1}, // 3
    {0,1,1,0,0,1,1}, // 4
    {1,0,1,1,0,1,1}, // 5
    {1,0,1,1,1,1,1}, // 6
    {1,1,1,0,0,0,0}, // 7
    {1,1,1,1,1,1,1}, // 8
    {1,1,1,1,0,1,1}  // 9
};

const byte esquerda[]    = {0,0,0,0,1,1,0};
const byte direita[]     = {0,1,1,0,0,0,0};
const byte pentatonica[] = {1,1,0,0,1,1,1};
const byte gravando[]    = {0,0,0,0,1,0,1};
const byte salvo[]       = {1,0,1,1,0,1,1};

// ==========================================
// ESTADO DO SISTEMA
// ==========================================

unsigned long ultimaMedicao = 0;
unsigned long ultimaMudanca = 0;
unsigned long ultimaVarredura = 0;
unsigned long inicioPressao = 0;

int candidato = 0;
int estavel = 0;

bool longoEnviado = false;

// ==========================================
// CONTROLE DO DISPLAY
// ==========================================

void limparDisplay() {

    for (int i = 0; i < 7; i++) {
        digitalWrite(segmentos[i], LOW);
    }

    digitalWrite(dpPin, LOW);
}

void mostrarSegmentos(
    const byte* padrao,
    bool ponto = false
) {

    for (int i = 0; i < 7; i++) {
        digitalWrite(segmentos[i], padrao[i]);
    }

    digitalWrite(dpPin, ponto ? HIGH : LOW);
}

void mostrarNota(char comando) {

    // Apagar display

    if (comando == '-') {
        limparDisplay();
        return;
    }

    // Instrumentos e modos gregos

    if (comando >= '0' && comando <= '9') {
        mostrarSegmentos(numeros[comando - '0']);
        return;
    }

    // Indicacao de maior

    if (comando == 'L') {
        mostrarSegmentos(esquerda);
        return;
    }

    // Indicacao de menor

    if (comando == 'R') {
        mostrarSegmentos(direita);
        return;
    }

    // Escala pentatonica

    if (comando == 'P') {
        mostrarSegmentos(pentatonica);
        return;
    }

    // Escala diatonica

    if (comando == 'T') {
        mostrarSegmentos(letras['D' - 'A']);
        return;
    }

    // Gravacao iniciada

    if (comando == 'r') {
        mostrarSegmentos(gravando);
        return;
    }

    // Gravacao salva

    if (comando == 'S') {
        mostrarSegmentos(salvo);
        return;
    }

    // Notas musicais e sustenidos

    char nota = comando;
    bool sustenido = false;

    switch (comando) {

        case 'c':
            nota = 'C';
            sustenido = true;
            break;

        case 'd':
            nota = 'D';
            sustenido = true;
            break;

        case 'f':
            nota = 'F';
            sustenido = true;
            break;

        case 'g':
            nota = 'G';
            sustenido = true;
            break;

        case 'a':
            nota = 'A';
            sustenido = true;
            break;
    }

    if (nota < 'A' || nota > 'G') {
        return;
    }

    mostrarSegmentos(
        letras[nota - 'A'],
        sustenido
    );
}

// ==========================================
// LEITURA DO TECLADO MATRICIAL
// ==========================================

int lerTeclado() {

    for (int l = 0; l < 4; l++) {

        digitalWrite(linhas[l], LOW);
        pinMode(linhas[l], OUTPUT);

        delayMicroseconds(10);

        for (int c = 0; c < 4; c++) {

            if (digitalRead(colunas[c]) == LOW) {

                pinMode(linhas[l], INPUT);

                return l * 4 + c + 1;
            }
        }

        pinMode(linhas[l], INPUT);
    }

    return 0;
}

// ==========================================
// EVENTOS DOS BOTOES
// ==========================================

bool suportaToqueLongo(int botao) {

    return botao == 12 || botao == 16;
}

void emitirBotao(
    int botao,
    bool longo = false
) {

    Serial.print(longo ? "LONG:" : "BTN:");
    Serial.println(botao);
}

// ==========================================
// CONTROLE DE TOQUES CURTOS E LONGOS
// ==========================================

void atualizarTeclado() {

    unsigned long agora = millis();

    if (agora - ultimaVarredura < INTERVALO_TECLADO) {
        return;
    }

    ultimaVarredura = agora;

    int botao = lerTeclado();

    // Detecta alteracao na leitura

    if (botao != candidato) {

        candidato = botao;
        ultimaMudanca = agora;
    }

    // Confirma alteracao apos debounce

    if (
        candidato != estavel &&
        agora - ultimaMudanca >= DEBOUNCE
    ) {

        // Finaliza a pressao anterior

        if (
            suportaToqueLongo(estavel) &&
            !longoEnviado
        ) {

            bool foiLongo =
                ultimaMudanca - inicioPressao >= TOQUE_LONGO;

            emitirBotao(estavel, foiLongo);
        }

        // Registra novo estado

        estavel = candidato;
        inicioPressao = ultimaMudanca;
        longoEnviado = false;

        // Botoes convencionais respondem imediatamente

        if (
            estavel != 0 &&
            !suportaToqueLongo(estavel)
        ) {

            emitirBotao(estavel);
        }
    }

    // Detecta toque longo sem esperar soltar

    if (
        suportaToqueLongo(estavel) &&
        candidato == estavel &&
        !longoEnviado &&
        agora - inicioPressao >= TOQUE_LONGO
    ) {

        emitirBotao(estavel, true);

        longoEnviado = true;
    }
}

// ==========================================
// SENSOR ULTRASSONICO
// ==========================================

void atualizarSensor() {

    unsigned long agora = millis();

    if (agora - ultimaMedicao < INTERVALO_SENSOR) {
        return;
    }

    ultimaMedicao = agora;

    digitalWrite(trigPin, LOW);
    delayMicroseconds(2);

    digitalWrite(trigPin, HIGH);
    delayMicroseconds(10);

    digitalWrite(trigPin, LOW);

    unsigned long duracao = pulseIn(
        echoPin,
        HIGH,
        30000
    );

    if (duracao > 0) {

        float distancia = duracao * 0.0343 / 2.0;

        Serial.print("Distancia: ");
        Serial.print(distancia, 2);
        Serial.println(" cm");

    } else {

        Serial.println("Sem resposta");
    }
}

// ==========================================
// INICIALIZACAO
// ==========================================

void setup() {

    Serial.begin(9600);

    pinMode(trigPin, OUTPUT);
    pinMode(echoPin, INPUT);
    pinMode(dpPin, OUTPUT);

    digitalWrite(trigPin, LOW);

    for (int i = 0; i < 7; i++) {
        pinMode(segmentos[i], OUTPUT);
    }

    for (int i = 0; i < 4; i++) {

        pinMode(linhas[i], INPUT);
        pinMode(colunas[i], INPUT_PULLUP);
    }

    limparDisplay();
}

// ==========================================
// LOOP PRINCIPAL
// ==========================================

void loop() {

    while (Serial.available() > 0) {

        mostrarNota(Serial.read());
    }

    atualizarTeclado();

    atualizarSensor();
}
