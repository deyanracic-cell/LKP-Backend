function loadInstruction(path){
   if (path && path !=''){
       var arr = path.split('.');
       var type = arr[arr.length-1];
       $('form')
            .find('a.instruction_a').attr('href',path).end()
           .find('input[name="instruction"]').val(path).end()
           .find('iframe.instruction_pdf').attr('src',get_url_pdf(path)).end();
       
       // Добавляем информацию о выбранном файле рядом с iframe
       var filename = path.split('/').pop();
       $('.instruction_filename').text('Выбран файл: ' + filename).show();
   } else {
       // Если файл не выбран, скрываем информацию о файле
       $('.instruction_filename').text('').hide();
   }
}