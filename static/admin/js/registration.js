
function loadFileTemplate(path){
   if (path && path !=''){
       var arr = path.split('.');
       var type = arr[arr.length-1];
       $('form')
            .find('a.file_template_a').attr('href',path).end()
           .find('input[name="file_template"]').val(path).end()
           .find('iframe.file_template_pdf').attr('src',get_url_pdf(path)).end();
   }
}