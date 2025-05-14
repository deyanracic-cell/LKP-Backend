/**
 * Created by kashko.iu on 26.08.2021.
 */
$(document).ready(function() {
    $("#input").cleditor({
                height: 450,
                colors: // colors in the color popup
                  "FFF FCC FC9 FF9 FFC 9F9 9FF CFF CCF FCF " +
                  "CCC F66 F96 FF6 FF3 6F9 3FF 6FF 99F F9F " +
                  "BBB F00 F90 FC6 FF0 3F3 6CC 3CF 66C C6C " +
                  "999 C00 F60 FC3 FC0 3C0 0CC 36F 63F C3C " +
                  "666 900 C60 C93 990 090 399 33F 60C 939 " +
                  "333 600 930 963 660 060 366 009 339 636 " +
                  "000 300 630 633 330 030 033 006 309 303 007112",
                  fonts: 'Roboto,Evolventa,Circe'});
});

document.addEventListener('DOMContentLoaded', function () {
    const selectAllRoles = document.getElementById('selectAllRoles');
    const roleCheckboxes = document.querySelectorAll('.role-container input[type="checkbox"]');

    selectAllRoles.addEventListener('change', function () {
        roleCheckboxes.forEach(function (checkbox) {
            checkbox.checked = selectAllRoles.checked;
        });
    });

    roleCheckboxes.forEach(function (checkbox) {
        checkbox.addEventListener('change', function () {
            if ([...roleCheckboxes].every(checkbox => checkbox.checked)) {
                selectAllRoles.checked = true;
            } else {
                selectAllRoles.checked = false;
            }
        });
    });
});