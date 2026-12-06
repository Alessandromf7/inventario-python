const botonAlternar = document.getElementById("alternar-menu");
const botonAbrir = document.getElementById("abrir-menu");
const fondoMenu = document.getElementById("fondo-menu");

const pantallaMovil = window.matchMedia("(max-width: 768px)");


// Recuperar la preferencia guardada

if (localStorage.getItem("menuContraido") === "true") {
    document.body.classList.add("menu-contraido");
}


// Actualizar los atributos de los botones

function actualizarBotones() {

    const contraido = document.body.classList.contains("menu-contraido");
    const abierto = document.body.classList.contains("menu-abierto");

    botonAbrir.setAttribute("aria-expanded", String(abierto));

    if (pantallaMovil.matches) {
        botonAlternar.setAttribute("aria-expanded", String(abierto));
        botonAlternar.setAttribute("aria-label", "Cerrar menú");
        botonAlternar.textContent = "✕";
    } else {
        botonAlternar.setAttribute("aria-expanded", String(!contraido));
        botonAlternar.setAttribute(
            "aria-label",
            contraido ? "Expandir menú" : "Contraer menú"
        );
        botonAlternar.textContent = "☰";
    }
}


// Abrir menú móvil

function abrirMenu() {
    document.body.classList.add("menu-abierto");
    actualizarBotones();
    botonAlternar.focus();
}


// Cerrar menú móvil

function cerrarMenu() {
    const estabaAbierto = document.body.classList.contains("menu-abierto");

    document.body.classList.remove("menu-abierto");
    actualizarBotones();

    if (estabaAbierto && pantallaMovil.matches) {
        botonAbrir.focus();
    }
}


// Alternar menú

botonAlternar.addEventListener("click", function () {

    if (pantallaMovil.matches) {
        cerrarMenu();
        return;
    }

    const contraido = document.body.classList.toggle("menu-contraido");

    localStorage.setItem("menuContraido", String(contraido));

    actualizarBotones();

});


botonAbrir.addEventListener("click", abrirMenu);

fondoMenu.addEventListener("click", cerrarMenu);


// Cerrar con la tecla Escape

document.addEventListener("keydown", function (evento) {

    if (evento.key === "Escape") {
        cerrarMenu();
    }

});


// Cerrar al cambiar de tamaño de pantalla

pantallaMovil.addEventListener("change", cerrarMenu);


// Configurar estado inicial

actualizarBotones();
// Configuración de apariencia

const selectorTema = document.getElementById("tema");

const preferenciaSistema = window.matchMedia(
    "(prefers-color-scheme: dark)"
);


// Aplicar el tema seleccionado

function aplicarTema(preferencia) {

    let temaActual = preferencia;

    if (preferencia === "automatico") {
        temaActual = preferenciaSistema.matches
            ? "oscuro"
            : "claro";
    }

    document.documentElement.setAttribute(
        "data-tema",
        temaActual
    );

}


// Recuperar la preferencia guardada

const temasValidos = ["claro", "oscuro", "automatico"];

let temaGuardado = localStorage.getItem("tema");

if (!temasValidos.includes(temaGuardado)) {
    temaGuardado = "automatico";
}

selectorTema.value = temaGuardado;

aplicarTema(temaGuardado);


// Detectar cambios del usuario

selectorTema.addEventListener("change", function () {

    const nuevoTema = selectorTema.value;

    localStorage.setItem("tema", nuevoTema);

    aplicarTema(nuevoTema);

});


// Detectar cambios de apariencia del sistema

preferenciaSistema.addEventListener("change", function () {

    if (selectorTema.value === "automatico") {
        aplicarTema("automatico");
    }

});
// Página de ajustes

const opcionesTema = document.querySelectorAll(
    'input[name="tema-ajustes"]'
);

const opcionesMenu = document.querySelectorAll(
    'input[name="menu-ajustes"]'
);

const botonRestablecer = document.getElementById(
    "restablecer-ajustes"
);

const estadoAjustes = document.getElementById(
    "estado-ajustes"
);


// Sincronizar los controles de ajustes

function sincronizarAjustes() {

    opcionesTema.forEach(function (opcion) {

        opcion.checked = opcion.value === selectorTema.value;

    });

    const contraido = document.body.classList.contains(
        "menu-contraido"
    );

    opcionesMenu.forEach(function (opcion) {

        opcion.checked = opcion.value === (
            contraido ? "contraido" : "expandido"
        );

    });

}


// Mostrar mensaje de confirmación

function confirmarPreferencias() {

    if (estadoAjustes) {

        estadoAjustes.textContent =
            "Preferencias guardadas correctamente.";

    }

}


// Cambiar apariencia desde ajustes

opcionesTema.forEach(function (opcion) {

    opcion.addEventListener("change", function () {

        selectorTema.value = opcion.value;

        selectorTema.dispatchEvent(
            new Event("change")
        );

    });

});


// Sincronizar cambios desde el menú lateral

selectorTema.addEventListener("change", function () {

    sincronizarAjustes();

    confirmarPreferencias();

});


// Cambiar la preferencia de navegación

opcionesMenu.forEach(function (opcion) {

    opcion.addEventListener("change", function () {

        const contraido = opcion.value === "contraido";

        document.body.classList.toggle(
            "menu-contraido",
            contraido
        );

        localStorage.setItem(
            "menuContraido",
            String(contraido)
        );

        actualizarBotones();

        sincronizarAjustes();

        confirmarPreferencias();

    });

});


// Sincronizar al utilizar el botón del menú

botonAlternar.addEventListener(
    "click",
    sincronizarAjustes
);


// Restablecer preferencias

if (botonRestablecer) {

    botonRestablecer.addEventListener("click", function () {

        const confirmar = window.confirm(
            "¿Deseas restablecer las preferencias?"
        );

        if (!confirmar) {
            return;
        }

        localStorage.removeItem("tema");

        localStorage.removeItem("menuContraido");

        selectorTema.value = "automatico";

        aplicarTema("automatico");

        document.body.classList.remove("menu-contraido");

        actualizarBotones();

        sincronizarAjustes();

        confirmarPreferencias();

    });

}


// Sincronización inicial

sincronizarAjustes();
