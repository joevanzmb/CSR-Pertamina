function toggleDrawer(button) {
    const wrapper = button.closest('.card-wrapper');
    const drawer = wrapper.querySelector('.evaluation-drawer');
    drawer.classList.toggle('active');
}

function toggleEditMode(button) {
    const drawer = button.closest('.evaluation-drawer');
    const displaySection = drawer.querySelector('.evaluation-display');
    const formSection = drawer.querySelector('.evaluation-form');

    if (displaySection && formSection) {
        displaySection.style.display = 'none';
        formSection.style.display = 'block';
    }
}