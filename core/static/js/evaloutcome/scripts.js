function toggleDrawer(button) {
    const wrapper = button.closest('.card-wrapper');
    const drawer = wrapper.querySelector('.evaluation-drawer');
    drawer.classList.toggle('active');
}

function toggleEditMode(button) {
    let displayEl;
    let formEl;

    // Determine if the clicked button is "Edit" or "Batal"
    if (button.classList.contains('edit-evaluation-btn')) {
        // Clicked "Edit Evaluasi" button
        displayEl = button.closest('.evaluation-display');
        formEl = displayEl.nextElementSibling; // Should be .evaluation-form-edit
    } else if (button.classList.contains('cancel-edit-btn')) {
        // Clicked "Batal" button
        formEl = button.closest('.evaluation-form-edit');
        displayEl = formEl.previousElementSibling; // Should be .evaluation-display
    } else {
        console.error("toggleEditMode: Button type not recognized.");
        return;
    }

    if (displayEl && formEl) {
        if (displayEl.style.display !== 'none') {
            // Currently showing display, switch to form
            displayEl.style.display = 'none';
            formEl.style.display = 'block';
        } else {
            // Currently showing form, switch to display
            displayEl.style.display = 'block';
            formEl.style.display = 'none';
        }
    } else {
        console.error("toggleEditMode: Could not find paired display/form elements.");
    }
}
