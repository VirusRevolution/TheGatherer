<script>
    let { overlayClosed = ev => {} } = $props();

    function ignore(ev){
        ev.stopPropagation();
        return false;
    }
    function onclick(ev){
        ev.stopPropagation();
        overlayClosed(ev);
        return false;
    }
</script>

<style>
    .shadow{
        position: fixed;
        inset: 0;
        z-index: 1000;
        display: flex;
        overflow: auto;
        padding: 3.5rem 1rem 1.5rem;
        box-sizing: border-box;
        background: rgba(0,0,0,0.8);
        backdrop-filter: blur(3px);
    }
    .overlay{
        margin: auto;
        max-width: 100%;
    }
    button{
        position: fixed;
        top: 10px;
        right: 10px;
        z-index: 1001;
    }
</style>

<div class="shadow" {onclick}>
    <div class="overlay" onclick={ignore}>
        <slot></slot>
    </div>
    <button {onclick}>
        <span class="symbol"></span>
        Close
    </button>
</div>