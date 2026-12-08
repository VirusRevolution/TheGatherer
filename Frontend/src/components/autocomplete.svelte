<script>
    let { getProposals = dummyGetProposals, placeholder, onSubmit = dummyOnSubmit, value = $bindable() } = $props();

    let timer = null;
    let input = null;

    let options = $state({
        proposals : [],
        selected : null
    });

    function commit(){
        return onSubmit(value) || false;
    }

    async function dummyGetProposals(val){
        console.log(`dummyGetProposals(${val})`)
        return [
            {
                display: `getProposals(${val}) not overridden.`,
                payload: {}
            },
            {
                display: `falling back to dummyGetProposals(…)`,
                payload: {}
            },
            {
                display: val,
                payload: val
            }
        ];
    }

    function dummyOnSubmit(val){
        alert(`onSumit(${val}) not implemented!`)
    }

    async function loadProposals(){
        reset();
        var term = value.split(' ').pop();
        if (term.length <3) return;
        options.proposals = await getProposals(term);
    }

    function mouseSelect(idx){
        options.selected=idx;
        pick();
        if (input) input.focus();
    }

    function onfocusout(ev){
        setTimeout(reset,100);
    }

    function pick(){
        //console.log({value});
        if (options.selected == null) return false;
        let picked = options.proposals[options.selected];
        reset();

        let replacement = picked.payload.replace?picked.payload.replace:picked.display;
        let parts = value.split(' ');
        //console.log({parts, replacement});
        parts.pop();
        parts.push(replacement);
        value = parts.join(' ');

        timer = setTimeout(loadProposals,400);
        return true;
    }

    function reset(){
        options.proposals = [];
        options.selected = null;
    }

    function select(delta){
        if (options.selected == null) options.selected = -1;
        options.selected += delta;
        if (options.selected < 0) options.selected = options.proposals.length -1;
        if (options.selected > options.proposals.length - 1) options.selected = 0;
    }

    function typed(ev){
        if (timer) clearTimeout(timer);
        if (!input) input = ev.target;
        if (ev.key == 'Enter') return pick() || commit();
        if (['ArrowLeft','ArrowRight'].includes(ev.key)) return;
        if (ev.key == 'ArrowDown') return select(+1);
        if (ev.key == 'ArrowUp') return select(-1);
        if (ev.key == 'Escape') return reset();
        //console.log(ev.key);
        timer = setTimeout(loadProposals,400);
    }
</script>

<style>
    input {
        color: black;
        border: 0 none;
        background: white;
        width: calc(100% - 185px);
        padding: 8px 155px 8px 30px;
        border-radius: 6px;
        max-width: 95%;
    }
    section{
        position: relative;
    }
    div{
        position: absolute;
        top: 40px;
        left: 20px;
        background: white;
        color: black;
        z-index: 60;
        border-radius: 0 0 8px 8px;
        border-width: 0 1px 1px 1px;
        border-color: black;
        border-style: solid;
        padding: 0;
    }
    ul{
        list-style-type: none;
        margin: 0;
        padding: 0;
    }
    li{
        padding: 5px;
    }
    .selected{
        background: rgb(253, 186, 116);
    }
</style>

<section>
<input type="text" {placeholder} bind:value onkeyup={typed} {onfocusout} />
{#if options.proposals.length > 0}
<div>
    <ul>
        {#each options.proposals as proposal,i}
        <li class={options.selected == i?'selected':''} onclick={ev => mouseSelect(i)}>{proposal.display}</li>
        {/each}
    </ul>
</div>
{/if}
</section>