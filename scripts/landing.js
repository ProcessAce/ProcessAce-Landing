const form = document.querySelector('form');
const interest = form.elements.interes;
const submit = form.querySelector('button');
const statusBox = form.querySelector('[role="status"]');
const demoLabel = submit.textContent;

function updateLabel() {
  submit.textContent = interest.selectedIndex === 0 ? demoLabel :
    interest.value === 'Cotización' ? 'Solicitar cotización →' : 'Consultar plan ' + interest.value + ' →';
  statusBox.textContent = '';
}

interest.addEventListener('change', updateLabel);
document.querySelectorAll('a[href="#contacto"]').forEach(link => {
  link.addEventListener('click', () => {
    interest.value = link.dataset.interest || interest.options[0].value;
    updateLabel();
  });
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  if (submit.disabled) return;
  const data = new FormData(form);
  if (data.has('botcheck')) return;
  submit.disabled = true;
  statusBox.textContent = 'Enviando solicitud…';
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 20000);
  try {
    const response = await fetch(form.action, {
      method: 'POST',
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      headers: { Accept: 'application/json' },
      body: data,
      signal: controller.signal
    });
    if (!response.ok || (await response.json()).success !== true) {
      throw new Error('Unconfirmed submission');
    }
    form.reset();
    updateLabel();
    statusBox.textContent = 'Gracias. Recibimos tu solicitud y te contactaremos por correo.';
  } catch {
    statusBox.textContent = 'No pudimos confirmar el envío. Conservamos los datos en este formulario para que puedas volver a intentarlo.';
  } finally {
    clearTimeout(timer);
    submit.disabled = false;
  }
});
