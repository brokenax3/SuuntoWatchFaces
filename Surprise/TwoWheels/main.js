function getUserInterface() {
  var view = 'wf';
  switch (+translate('[viewMode]')) {
    case 1:
      view = 'wf-lowp-{{DISPLAY_ID}}'; // always-on / low power
      break;
    case 2:
      view = 'wf-preview-{{DISPLAY_ID}}'; // watch face picker
      break;
    default:
      view = 'wf';
      break;
  }
  return {
    template: view
  };
}
