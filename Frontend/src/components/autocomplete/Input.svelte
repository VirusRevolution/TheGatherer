<!--

This component implements an autocomplete input field:
The user can enter any text. Then a getProposals() method is fed with this text and the results of that method are displayed as selectable options.

the attributes:

* editable (false): determines if the value can be edited after selection
* placeholder (""): any string that is set as placeholder for the autocomplete input
* preset (null): the initial value for the input field

the methods:

* display(entry): maps an entry in the options list to its display value. Default: identity
* getProposals(key): function that returns proposals for the given key. This method must return an array of strings/objects
* commit(value): this method is called, when the user selects an option from an non-editable list or presses enter after selecting an entry from a editable list
-->
<script>
	let { commit = defaultCommit, editable = false, display = defaultDisplay, getProposals = defaultProposals, input_id = null, placeholder = "", preset = null, value = $bindable() } = $props();

	let input_value = $state(preset);
	let proposals = $state({ options: [], selected: null });
	let timer = null; // send request only after some delay
	let input;

	function defaultCommit(value){
		alert(JSON.stringify(value));
	}

	function defaultDisplay(option){
		return option.text ? option.text : option;
	}

	function defaultProposals(key){
		console.log(`defaultProposals(${key})`);
		return [
			{
				text: `defaultProposals(${key}) not overridden!`,
				other_prop: 42
			},
			{
				text: `falling back to defaultProposals(${key}).`,
				dummy: 23
			},
			{
				text: `searched key: ${key}`,
				value: key
			}
		]
	}

    async function loadProposals(){
        reset();
        if (!input_value || input_value.length <2) return;
        const json = await getProposals(input_value);
        console.log(json);
        proposals.options = json;

    }

    function onEnter(){ // set the selected option as current value of the Input
        if (proposals.selected == null) return;
        doSelect(proposals.selected);
    }

	function doSelect(idx){
		value = proposals.options[idx];
		reset();
        input_value = display(value);
        if (editable) return; // we do not commit directly
        commit(value);
	}

	function onfocusout(ev){
		reset();
	}

    function onkeydown(ev){
    	if (ev.key == 'Enter') ev.preventDefault();
    }


    function reset(){
        if (timer) clearTimeout(timer);
        proposals.options = [];
        proposals.selected = null;
    }

    function select(delta){
        if (proposals.selected == null) proposals.selected = -1;
        proposals.selected += delta;
        if (proposals.selected < 0) proposals.selected = proposals.options.length -1;
        if (proposals.selected > proposals.options.length - 1) proposals.selected = 0;
    }


	function typed(ev){
		ev.preventDefault();
		ev.stopPropagation();
		if (timer) clearTimeout(timer);
		if (ev.key == 'Enter') return onEnter();
		if (['ArrowLeft','ArrowRight'].includes(ev.key)) return;
        if (ev.key == 'ArrowDown') return select(+1);
        if (ev.key == 'ArrowUp') return select(-1);
		if (ev.key == 'Escape') return reset();
		if (editable) value = input_value;
		timer = setTimeout(loadProposals,400);
	}
</script>

<style>
	.selected{
		background: black;
	}
    section{
        position: relative;
    }
    div{
        position: absolute;
        top: 30px;
        left: 5px;
        z-index: 60;
        background: #222;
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
</style>

<section>
	<input bind:this={input} type="text" id={input_id} {placeholder} bind:value={input_value} onkeyup={typed} {onkeydown} {onfocusout} />
	{#if proposals.options.length > 0}
	<div>
		<ul>
			{#each proposals.options as option,i}
			<li class={proposals.selected == i?'selected':''} onclick={ev => doSelect(i)}>{display(option)}</li>
			{/each}
		</ul>
	</div>
	{/if}
</section>

<!--<pre style="text-align: left">Value:<code>{JSON.stringify(value, null, 2)}</code></pre><!-- -->