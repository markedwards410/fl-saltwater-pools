(function(){
  "use strict";
  function $(id){return document.getElementById(id);}
  function num(id){var el=$(id); if(!el) return NaN; var v=parseFloat(el.value); return isFinite(v)?v:NaN;}
  function fmt(n,d){return n.toLocaleString("en-US",{maximumFractionDigits:d===undefined?0:d,minimumFractionDigits:d===undefined?0:d});}
  function money(n){return "$"+fmt(Math.round(n/10)*10);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

  // County jump
  var jump=$("county-jump");
  if(jump){jump.addEventListener("submit",function(ev){ev.preventDefault();var v=$("county-select").value; if(v){window.location.href=v;}});}

  // County filter
  var cf=$("county-filter"), grid=$("county-grid");
  if(cf&&grid){cf.addEventListener("input",function(){
    var q=cf.value.trim().toLowerCase(), shown=0;
    grid.querySelectorAll(".county-card").forEach(function(c){var ok=!q||c.getAttribute("data-county").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("county-empty").hidden=shown>0;
  });}

  // Listing filter
  var lf=$("listing-filter"), lg=$("listing-grid");
  if(lf&&lg){lf.addEventListener("input",function(){
    var q=lf.value.trim().toLowerCase(), shown=0;
    lg.querySelectorAll(".listing").forEach(function(c){var ok=!q||c.getAttribute("data-search").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("listing-empty").hidden=shown>0;
  });}

  // Volume helper
  var apply=$("v-apply");
  function volume(){var l=num("v-length"),w=num("v-width"),d=num("v-depth"); if(!(l>0&&w>0&&d>0)) return NaN; return l*w*d*7.5;}
  ["v-length","v-width","v-depth"].forEach(function(id){var el=$(id); if(el) el.addEventListener("input",function(){var v=volume(); $("v-result").textContent=isFinite(v)?"Estimated volume: "+fmt(v)+" gallons":"";});});
  if(apply){apply.addEventListener("click",function(){var v=volume(); if(isFinite(v)){$("salt-gallons").value=Math.round(v); $("v-result").textContent="Estimated volume: "+fmt(v)+" gallons (copied to pool volume).";}else{$("v-result").textContent="Enter length, width, and average depth first.";}});}

  // Salt calculator
  var sf=$("salt-form");
  if(sf){sf.addEventListener("submit",function(ev){
    ev.preventDefault();
    var out=$("salt-result"), g=num("salt-gallons"), cur=num("salt-current"), tgt=num("salt-target");
    if(!(g>0)){out.innerHTML='<p class="reminder">Please enter your pool volume in gallons.</p>';return;}
    if(!(cur>=0)){out.innerHTML='<p class="reminder">Please enter your current salt level in ppm (enter 0 if unknown or freshly filled).</p>';return;}
    if(!(tgt>0)){out.innerHTML='<p class="reminder">Please enter a target salt level in ppm.</p>';return;}
    var rain='<div class="reminder"><strong>Florida rain &amp; hurricane reminder:</strong> heavy summer downpours, tropical storms, and hurricane flooding can dilute salt (and stabilizer). After big rain or a storm, pump out excess water only down to the normal level, then retest salt before adding more. Add salt gradually and retest after about 24 hours.</div>';
    if(tgt<=cur){
      out.innerHTML='<h3>No salt needed</h3><p>Your current salt ('+fmt(cur)+' ppm) is already at or above your target ('+fmt(tgt)+' ppm). If salt is far above the manufacturer\'s range, partial draining and refilling is usually how it is lowered.</p>'+rain;
      return;
    }
    var lbs=g*(tgt-cur)*8.34/1000000, bags=lbs/40;
    out.innerHTML='<h3>Salt to add</h3><div class="result-row"><div class="result-box"><span>Pool salt</span><div class="big">'+fmt(lbs,1)+' lbs</div></div><div class="result-box"><span>40-lb bags (exact)</span><div class="big">'+fmt(bags,2)+'</div><small class="buy-note">Buy '+Math.ceil(bags-1e-9)+' bag'+(Math.ceil(bags-1e-9)===1?'':'s')+'</small></div></div>'+
      '<p>To raise '+fmt(g)+' gallons from '+fmt(cur)+' ppm to '+fmt(tgt)+' ppm ('+fmt(tgt-cur)+' ppm increase).</p>'+rain;
  });}

  // Salt cell finder
  var CELLS={
    hayward:{name:"Hayward AquaRite", cells:[{m:"T-CELL-3",r:15000,p:"$250–$500"},{m:"T-CELL-9",r:25000,p:"$450–$900"},{m:"T-CELL-15",r:40000,p:"$500–$1,100"}], spec:"https://www.hayward.com/", specLabel:"Hayward official site"},
    pentair:{name:"Pentair IntelliChlor", cells:[{m:"IC20",r:20000,p:"$600–$1,600"},{m:"IC40",r:40000,p:"$700–$1,900"},{m:"IC60",r:60000,p:"$900–$2,100"}], spec:"https://www.pentair.com/en-us/pool-spa/education-support/professional-support/pool-and-spa-education/intellichlor-ic20-ic40-ic60-salt-chlorine-generators.html", specLabel:"Pentair IntelliChlor specs"},
    jandy:{name:"Jandy AquaPure", cells:[{m:"PLC700",r:12000,p:"$500–$900"},{m:"PLC1400",r:40000,p:"$700–$1,300"}], spec:"https://www.jandy.com/", specLabel:"Jandy official site"},
    "circupool-rj":{name:"CircuPool RJ+", cells:[{m:"RJ-30+",r:30000,p:"$250–$500 (replacement cell)"},{m:"RJ-45+",r:45000,p:"$300–$600 (replacement cell)"},{m:"RJ-60+",r:60000,p:"$350–$700 (replacement cell)"}], spec:"https://www.circupool.com/compare-model-lines.html", specLabel:"CircuPool model comparison"},
    "circupool-sj":{name:"CircuPool SJ", cells:[{m:"SJ-20",r:20000,p:"$150–$350 (replacement cell)"},{m:"SJ-35",r:35000,p:"$200–$400 (replacement cell)"},{m:"SJ-45",r:45000,p:"$250–$450 (replacement cell)"}], spec:"https://www.circupool.com/compare-model-lines.html", specLabel:"CircuPool model comparison"}
  };
  var cfm=$("cell-form");
  if(cfm){
    if(!$("cell-gallons").value && $("salt-gallons")){}
    cfm.addEventListener("submit",function(ev){
      ev.preventDefault();
      var out=$("cell-result"), brand=$("cell-brand").value, g=num("cell-gallons");
      var cushEl=document.querySelector('input[name="cushion"]:checked'), cush=cushEl?parseFloat(cushEl.value):1.5;
      if(!(g>0)){out.innerHTML='<p class="reminder">Please enter your pool volume in gallons.</p>';return;}
      var sys=CELLS[brand], need=g*cush, pick=null, base=null;
      sys.cells.forEach(function(c){ if(!pick && c.r>=need) pick=c; if(!base && c.r>=g) base=c; });
      var largest=sys.cells[sys.cells.length-1];
      var html='<h3>'+esc(sys.name)+' recommendation</h3>';
      if(pick){
        html+='<div class="result-box"><span>Recommended cell (sized for '+cush+'× your pool)</span><div class="big">'+esc(pick.m)+'</div><small>Rated up to '+fmt(pick.r)+' gallons</small></div>';
        html+='<p>Your pool: '+fmt(g)+' gallons. Florida sizing target: '+fmt(need)+' gallons ('+cush+'×). Typical replacement price: <strong>'+esc(pick.p)+'</strong>.</p>';
        if(base && base.m!==pick.m){html+='<p class="small">A cell rated just for your actual volume would be the '+esc(base.m)+' (up to '+fmt(base.r)+' gal). Upsizing lets the cell run at a lower output, which helps it keep up in Florida\'s long swim season and can extend cell life.</p>';}
      }else{
        html+='<div class="reminder">A '+cush+'× target of '+fmt(need)+' gallons is larger than the biggest single '+esc(sys.name)+' cell listed here ('+esc(largest.m)+', up to '+fmt(largest.r)+' gal). Ask a pool pro about the largest available cell or a multi-cell setup.</div>';
        pick=largest;
      }
      var q=encodeURIComponent(sys.name.split(" (")[0]+" "+pick.m+" salt cell");
      html+='<div class="links-row"><a class="btn btn-outline btn-sm" href="'+sys.spec+'" target="_blank" rel="noopener noreferrer">'+esc(sys.specLabel)+'</a><a class="btn btn-primary btn-sm" href="https://www.amazon.com/s?k='+q+'&tag=mefromdm-20" target="_blank" rel="noopener noreferrer sponsored">Check '+esc(pick.m)+' on Amazon</a></div><p class="small muted" style="margin-top:.5rem"><em>Affiliate link: As an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</em></p>';
      out.innerHTML=html;
    });
  }

  // Conversion estimator
  var CONV={
    small:{label:"small pool (up to 15,000 gal)", sys:[500,1400], salt:[30,80], bags:"about 8–12"},
    medium:{label:"medium pool (15,000–25,000 gal)", sys:[700,1800], salt:[50,110], bags:"about 12–19"},
    large:{label:"large pool (25,000–40,000 gal)", sys:[1000,2600], salt:[80,170], bags:"about 19–30"}
  };
  var conv=$("conv-form");
  function renderConv(){
    var out=$("conv-result"); if(!out) return;
    var size=$("conv-size").value, instEl=document.querySelector('input[name="installer"]:checked'), inst=instEl?instEl.value:"pro";
    var c=CONV[size], rows=[], lo=0, hi=0;
    function row(label,a,b,note){lo+=a;hi+=b;rows.push('<tr><td>'+label+(note?'<br><small class="muted">'+note+'</small>':'')+'</td><td>'+money(a)+' – '+money(b)+'</td></tr>');}
    row("Salt chlorine generator system (upsized for Florida)",c.sys[0],c.sys[1]);
    row("Pool salt for the initial fill",c.salt[0],c.salt[1],c.bags+" 40-lb bags, depending on volume");
    if(inst==="pro"){
      row("Licensed installation labor (plumbing, electrical hookup, bonding)",400,1500);
    }else{
      row("DIY fittings, bonding wire & supplies",50,250,"Electrical connections may still need a licensed electrician");
    }
    var who=inst==="pro"?"licensed Florida pool contractor":"DIY";
    out.innerHTML='<h3>Estimated budget: '+who+'</h3><table class="breakdown"><thead><tr><th>Item</th><th>Estimate</th></tr></thead><tbody>'+rows.join("")+'</tbody><tfoot><tr><td>Estimated total, '+esc(c.label)+'</td><td>'+money(lo)+' – '+money(hi)+'</td></tr></tfoot></table>'+
      '<div class="reminder"><strong>First-year note:</strong> after converting, you buy far fewer chlorine tabs or liquid chlorine, which offsets part of the upfront cost. You will still buy salt occasionally, plus acid for pH, stabilizer, and eventually a replacement cell (often several hundred to over a thousand dollars). Actual savings depend on your pool and chemical prices.</div>';
  }
  if(conv){conv.addEventListener("submit",function(ev){ev.preventDefault();renderConv();}); renderConv();}

  // Quote request form: build a pre-filled mailto: email locally (no third-party form service)
  function qval(form,name){var el=form.elements[name]; return el?String(el.value||"").trim():"";}
  function copyText(text,done,fallbackBox){
    function fallback(){
      var ta=fallbackBox;
      if(ta){ta.hidden=false; ta.value=text; ta.focus(); ta.select();
        try{ if(document.execCommand("copy")){ done("Copied!"); return; } }catch(e){}
        done("Select the text below and copy it.");
      } else { done("Copying isn't available in this browser."); }
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){done("Copied!");},fallback);
    } else { fallback(); }
  }
  var qforms=document.querySelectorAll("form.quote-form");
  Array.prototype.forEach.call(qforms,function(form){
    form.addEventListener("submit",function(ev){
      ev.preventDefault();
      var missing=null;
      ["name","contact","county","service"].forEach(function(n){
        var el=form.elements[n]; if(!el) return;
        var ok=qval(form,n)!=="";
        if(el.setCustomValidity) el.setCustomValidity(ok?"":"Please fill out this field.");
        if(!ok&&!missing) missing=el;
      });
      if(missing){ if(form.reportValidity) form.reportValidity(); else missing.focus(); return; }
      var to=form.getAttribute("data-quote-to");
      var kind=form.getAttribute("data-quote-kind")||"Quote";
      var name=qval(form,"name"), contact=qval(form,"contact"), county=qval(form,"county"), service=qval(form,"service"), details=qval(form,"details");
      var subj=county+" "+kind+" Quote Request";
      var body="Hello,\n\nI would like to request a free local quote.\n\n"+
        "Name: "+name+"\n"+
        "Contact (email or phone): "+contact+"\n"+
        "County: "+county+"\n"+
        "Service needed: "+service+"\n"+
        "Project details: "+(details||"(none provided)")+"\n\n"+
        "Thank you!";
      var href="mailto:"+to+"?subject="+encodeURIComponent(subj)+"&body="+encodeURIComponent(body);
      var status=form.querySelector(".quote-status");
      if(status){
        status.innerHTML='<p>Your email app should open with your quote request pre-filled to <strong>'+esc(to)+'</strong>. Didn\'t open? <a class="quote-open-link" href="'+esc(href)+'">Open email link</a> or tap <strong>Copy request text</strong> below.</p>'+
          '<div class="quote-status-actions"><button type="button" class="btn btn-primary btn-sm quote-copy">Copy request text</button><span class="quote-copy-done" aria-live="polite"></span></div>'+
          '<textarea class="quote-copy-fallback" rows="7" readonly hidden aria-label="Quote request text"></textarea>';
        status.hidden=false;
        var btn=status.querySelector(".quote-copy");
        var full="To: "+to+"\nSubject: "+subj+"\n\n"+body;
        btn.addEventListener("click",function(){
          copyText(full,function(msg){status.querySelector(".quote-copy-done").textContent=msg;},status.querySelector(".quote-copy-fallback"));
        });
      }
      window.location.href=href;
    });
    form.addEventListener("input",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
    form.addEventListener("change",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
  });
})();
