#!/bin/bash

#set -x

GENXML=genxml

#function parseQuery () {
#
#  TYPE1=$1
#  START1=$2
#  END1=$3
#
#  TYPE2=$4
#  START2=$5
#  END2=$6
#
#  TYPE3=$7
#  START3=$8
#  END3=$9
#  
#  if [ "$#" -gt 9 ]; then
#    shift 9
#
#    TYPE4=$1
#    START4=$2
#    END4=$3
#
#    TYPE5=$4
#    START5=$5
#    END5=$6
#    
#  fi
#
#}


if [ "$REQUEST_METHOD" = "POST" ]; then
  read QUERY_STRING
  REQUEST_METHOD=GET
  export REQUEST_METHOD
  export QUERY_STRING
fi


#IFS="|"
#parseQuery $QUERY_STRING
#if [ -z $START1 ]; then #if START1 is empty maybe the browser encoded the query
#  QUERY_STRING=$(echo $QUERY_STRING | sed 's/%7[c,C]/|/g')
#  parseQuery $QUERY_STRING
#fi
#IFS=" "

QUERY_STRING=$(echo $QUERY_STRING | sed 's/%7[c,C]/ /g' | sed 's/|/ /g' )

#echo -e "Content-type: text/xml\nCache-Control: no-cache\nExpires: -1\n"

#echo -e "<PCOWEB>\n  <PCO>"
#$GENXML $TYPE1 $START1 $END1 $TYPE2 $START2 $END2  $TYPE3 $START3 $END3 $TYPE4 $START4 $END4 $TYPE5 $START5 $END5
#if [ ! -z $TYPE2 ]; then $GENXML $TYPE2 $START2 $END2; fi
#if [ ! -z $TYPE3 ]; then $GENXML $TYPE3 $START3 $END3; fi
#if [ ! -z $TYPE4 ]; then $GENXML $TYPE4 $START4 $END4; fi
#if [ ! -z $TYPE5 ]; then $GENXML $TYPE5 $START5 $END5; fi
#echo -e "  </PCO>\n</PCOWEB>"

$GENXML $QUERY_STRING

