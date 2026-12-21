<script>
	import { get } from '../lib/api.svelte';

	import Overlay   from './Overlay.svelte';
	import RamanForm from './RamanForm.svelte';

	let { experiment, displayRaman, selected = $bindable() } = $props();
	let raman = $state(null);
	let form = $state(false);

	async function load(experimentId){
		const resp = await get(`raman/${experimentId}`);
		if (resp.ok) {
			const record = await resp.json();
			if (experiment?.id === experimentId) raman = record;
		}
	}

	function onclick(){
		selected = raman;
		displayRaman(raman);
	}

	function overlayClosed(){
		form = false;
	}

	function ramanSaved(record){
		if (experiment?.id !== record.experiment) return;
		raman = record;
		form = false;
	}

	function update(){
		raman = null;
		form = false;
		if (experiment) load(experiment.id);
	}

	$effect(update);
</script>

{#if raman}
<button {onclick} class={selected == raman ? 'selected' : ''}>Raman spectroscopy</button>
{:else if form}
<Overlay {overlayClosed}>
	<RamanForm {experiment} onSave={ramanSaved} />
</Overlay>
{:else}
<button onclick={() => form = true}>Add Raman Spectroscopy Data</button>
{/if}