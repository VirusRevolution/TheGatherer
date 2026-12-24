<script>
    let { overlayClosed = ev => {} } = $props();

    let changed = false;

    function markChanged(){
        changed = true;
    }
    function onclick(ev){
        ev.stopPropagation();
        if (changed && !window.confirm('Discard unsaved changes?')) return;
        overlayClosed(ev);
        return false;
    }
</script>

<style>
    .shadow{
        position: absolute;
        top: 0;
        bottom: 0;
        right: 0;
        left: 0;
        background: rgba(0,0,0,0.8);
        backdrop-filter: blur(3px)
    }
    .overlay{
	    position: absolute;
	    top: 50%;
	    left: 50%;
	    transform: translateX(-50%) translateY(-50%);
    }
    button{
        position: fixed;
        top: 0;
        right: 0;
        margin-top: 10px;
    }
</style>

<div class="shadow">
    <div class="overlay" oninput={markChanged} onchange={markChanged}>
        <slot></slot>
    </div>
    <button type="button" {onclick}>
        <span class="symbol"></span>
        Close
    </button>
</div>