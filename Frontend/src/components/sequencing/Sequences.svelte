<script>
	import { onMount } from 'svelte';
	import { get } from '../../lib/api.svelte';

	import Form    from './Form.svelte';
	import Overlay from '../Overlay.svelte';

	let { displaySequencing = defaultDisplay, experiment, canEdit, selected = $bindable() } = $props();
	let sequencing = $state(null);
	let form       = $state(false);

	let missing = $state(false);

	function defaultDisplay(sequencing){
		console.log('displaySequencing(…)',sequencing);
	}

	async function load(){
		const resp = await get(`sequencing/${experiment.id}`);
		if (resp.ok) sequencing = await resp.json();
		else missing = resp.status === 404;
	}

	async function onclick(){
		selected = sequencing;
		displaySequencing(sequencing);
	}

	function overlayClosed(){
		form = false;
	}

	function sequenceSaved(seq){
		if (sequencing) Object.assign(sequencing, seq);
		else sequencing = seq;
		form = false;
	}

	onMount(load);
</script>

<tr>
    <th scope="row">Sequencing experiment</th>
    <td>
        <button disabled={!canEdit || !missing || !!sequencing} onclick={() => form = true}>Add Sequencing Data</button>
    </td>
    <td>
        <button disabled={!canEdit || !sequencing} onclick={() => form = true}>Edit Sequencing Data</button>
        {#if form}
        <Overlay {overlayClosed} fixed>
            <Form {experiment} existing={sequencing} onSave={sequenceSaved} />
        </Overlay>
        {/if}
    </td>
    <td class="row-records">
        {#if sequencing}
        <button class:selected={selected === sequencing} {onclick}>Sequencing: {sequencing.strategy.sequencer}</button>
        {/if}
    </td>
</tr>
