'use strict';
const oldPage=Number((location.hash.match(/^#page-(\d+)$/)||[])[1])||1;
const sections=['association','planning','junggoje','junggoje','junggoje','han-family','han-family','han-family','sim-family','sim-family','sim-family','sim-family','hong-story','hong-story','hong-story','yeom-story','yeom-story','yeom-story','lee-story','lee-story','closing','references'];
location.replace('index.html#'+(sections[oldPage-1]||'artists'));
