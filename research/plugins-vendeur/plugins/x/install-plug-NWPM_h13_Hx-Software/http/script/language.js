  var language;
  var lang;
  if (navigator.appName == 'Netscape')
  language = navigator.language? navigator.language : navigator.userLanguage
  else language = navigator.browserLanguage;
      if (language.indexOf('de') > -1) lang = "de";
 else if (language.indexOf('en') > -1) lang = "en";
 else if (language.indexOf('fr') > -1) lang = "fr";
 else if (language.indexOf('it') > -1) lang = "it";
 else if (language.indexOf('nl') > -1) lang = "nl";
 else if (language.indexOf('pt') > -1) lang = "pt";
 else if (language.indexOf('pl') > -1) lang = "pl";
 else if (language.indexOf('sv') > -1) lang = "sv";
 else if (language.indexOf('es') > -1) lang = "es";
 else if (language.indexOf('fi') > -1) lang = "fi";
 else if (language.indexOf('no') > -1) lang = "no";
 else if (language.indexOf('da') > -1) lang = "da";
 else lang = "en";
 var language1 = "<script type=text/javascript src=../lang/" + lang + "_language.js>";
         document.write(language1);