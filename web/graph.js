(() => {
  // Gate anchors lie on the boundary of their respective centre.
  const centres = [
    ['Head','300,20 212,108 388,108',300,78,'#f6cd6c',
      [[64,244,108],[61,300,108],[63,356,108]]],
    ['Ajna','212,164 388,164 300,251',300,197,'#7bc9be',
      [[47,244,164],[24,300,164],[4,356,164],[17,252,204],[43,300,251],[11,348,204]]],
    ['Throat','229,302 371,302 371,403 229,403',300,355,'#f5c77c',
      [[62,252,302],[23,300,302],[56,348,302],[16,229,330],[20,229,372],
       [35,371,321],[12,371,353],[45,371,385],[31,255,403],[8,300,403],[33,345,403]]],
    ['G','300,451 392,543 300,635 208,543',300,544,'#f6cd6c',
      [[1,300,451],[7,255,496],[13,345,496],[10,208,543],[25,392,543],
       [15,255,590],[46,345,590],[2,300,635]]],
    ['Ego','463,518 413,606 513,606',463,580,'#f39986',
      [[21,463,518],[51,438,562],[26,430,606],[40,495,606]]],
    ['Spleen','38,553 179,709 38,819',87,708,'#83cbbc',
      [[48,38,553],[57,85,605],[44,129,654],[50,179,709],[32,132,746],[28,85,782],[18,38,819]]],
    ['Solar Plexus','562,614 421,729 562,839',511,729,'#f6cd6c',
      [[36,562,614],[22,532,638],[37,481,680],[6,421,729],[49,468,766],[55,515,802],[30,562,839]]],
    ['Sacral','229,693 371,693 371,805 229,805',300,749,'#f39986',
      [[5,255,693],[14,300,693],[29,345,693],[34,229,715],[27,229,766],
       [59,371,729],[42,255,805],[3,300,805],[9,345,805]]],
    ['Root','229,867 371,867 371,977 229,977',300,924,'#7bc9be',
      [[53,255,867],[60,300,867],[52,345,867],[54,229,893],[38,229,925],
       [58,229,957],[19,371,893],[39,371,925],[41,371,957]]]
  ];
  const curves = {
    '10-20':'C200 467 201 416','10-34':'C202 606 214 653',
    '10-57':'Q135 539','20-34':'C115 471 155 580',
    '20-57':'C116 399 90 515','34-57':'Q154 645',
    '16-48':'Q41 346','21-45':'Q462 411',
    '12-22':'C519 369 516 480','35-36':'C570 348 558 504',
    '26-44':'C406 674 288 651','27-50':'Q195 765',
    '37-40':'Q484 645','18-58':'Q64 954','28-38':'Q106 915',
    '32-54':'Q160 871','19-49':'Q437 866','39-55':'Q483 912',
    '30-41':'Q521 951'
  };
  let serial = 0;

  window.renderGraph = function renderGraph(container, graph, filter, onSelect) {
    function add(parent, tag, attrs = {}, text) {
      const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
      for (const [key, val] of Object.entries(attrs)) node.setAttribute(key, val);
      if (text !== undefined) node.textContent = text;
      parent.appendChild(node);
      return node;
    }
    container.replaceChildren();
    const id = 'bodygraph-' + ++serial;
    const svg = add(container, 'svg', {
      id, viewBox:'0 0 600 1004', role:'group', 'aria-label':'Interactive BodyGraph',
      style:'display:block;width:100%;height:auto;background:#fcfaf3;border-radius:16px;font-family:system-ui,sans-serif',
      'text-anchor':'middle','dominant-baseline':'central'
    });
    const defs = add(svg,'defs');
    const stripe = add(defs,'pattern',{id:id+'-both',width:8,height:8,
      patternUnits:'userSpaceOnUse',patternTransform:'rotate(35)'});
    const ink = '#181d22', red = '#bd342f';
    add(stripe,'rect',{width:8,height:8,fill:ink});
    add(stripe,'rect',{width:4,height:8,fill:red});
    const paints = {inactive:'#fff',personality:ink,design:red,both:'url(#'+id+'-both)'};
    add(defs,'style',{},`
      #${id} g[role=button] {cursor:pointer;outline:none}
      #${id} g:is(:focus,:hover,[aria-pressed=true]) > .edge {stroke:#096aa7;stroke-width:5}
      #${id} g:is(:focus,:hover,[aria-pressed=true]) > .rail {stroke:#096aa7;stroke-width:17}
    `);
    let selected;
    function button(kind,value,label) {
      const node = add(svg,'g',{role:'button',tabindex:0,'aria-label':label,'aria-pressed':false});
      add(node,'title',{},label);
      function select() {
        selected?.setAttribute('aria-pressed',false);
        selected = node;
        node.setAttribute('aria-pressed',true);
        onSelect(kind,value);
      }
      node.addEventListener('click',select);
      node.addEventListener('keydown',event => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          if (!event.repeat) select();
        }
      });
      return node;
    }
    const points = {};
    const visible = new Set();
    for (const [, , , , , gates] of centres) {
      for (const [gate,x,y] of gates) points[gate] = [x,y];
    }
    function project(state) {
      if (filter === 'design' || filter === 'personality')
        return state === 'both' || state === filter ? filter : 'inactive';
      return state;
    }
    for (const channel of graph.channels) {
      const [a,b] = channel.gates;
      const show = !['defined','hanging'].includes(filter) || channel.status === filter;
      const node = button('channel',channel,`Channel ${a}–${b}, ${channel.status}, ${channel.halves.join(' and ')}`);
      const d = 'M'+points[a]+' '+(curves[a+'-'+b] || 'L')+' '+points[b];
      const path = {d,fill:'none',pathLength:100};
      add(node,'path',{...path,class:'rail',stroke:'#adb5ac','stroke-width':12});
      channel.halves.forEach((source,i) => {
        const state = show ? project(source) : 'inactive';
        if (state !== 'inactive') visible.add(channel.gates[i]);
        add(node,'path',{...path,stroke:paints[state],'stroke-width':9,
          'stroke-dasharray':'50 50','stroke-dashoffset':i*50});
      });
      add(node,'path',{...path,stroke:'transparent','stroke-width':22});
    }
    for (const [name,polygon,x,y,color,gates] of centres) {
      const state = graph.centres[name];
      const node = button('centre',name,name+' centre, '+state);
      add(node,'polygon',{points:polygon,fill:state==='defined'?color:'#fffef9',
        class:'edge',stroke:'#62766e','stroke-width':2,'stroke-linejoin':'round'});
      const words = name.split(' ');
      words.forEach((word,i) => add(node,'text',{x,y:y+(i-(words.length-1)/2)*17,
        fill:'#20352f','font-size':15,'font-weight':650},word));
      for (const [gate,cx,cy] of gates) {
        const source = graph.gates[gate];
        const mark = button('gate',gate,`Gate ${gate}, ${name}, ${source}`);
        const active = visible.has(gate);
        add(mark,'circle',{cx,cy,r:14,class:'edge',stroke:active?'#fff':'#87968d',
          'stroke-width':1.6,fill:active?paints[project(source)]:'#fff'});
        add(mark,'text',{x:cx,y:cy,fill:active?'white':ink,'font-size':15,'font-weight':700},gate);
      }
    }
  };
})();
