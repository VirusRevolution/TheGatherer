<script>
	import { get } from '../lib/api.svelte';

	import Overlay   from './Overlay.svelte';
	import RamanSpectroscopyForm from './RamanSpectroscopyForm.svelte';

	let { experiment, displayRamanSpectroscopy, selected = $bindable() } = $props();
	let ramanSpectroscopy = $state(null);
	let form = $state(false);

	async function load(experimentId){
		const resp = await get(`raman-spectroscopy/${experimentId}`);
		if (resp.ok) {
			const record = await resp.json();
			if (experiment?.id === experimentId) ramanSpectroscopy = record;
		}
	}

	function onclick(){
		selected = ramanSpectroscopy;
		displayRamanSpectroscopy(ramanSpectroscopy);
	}

	function overlayClosed(){
		form = false;
	}

	function ramanSpectroscopySaved(record){
		if (experiment?.id !== record.experiment) return;
		ramanSpectroscopy = record;
		form = false;
	}

	function update(){
		ramanSpectroscopy = null;
		form = false;
		if (experiment) load(experiment.id);
	}

	$effect(update);
</script>

{#if ramanSpectroscopy}
<button {onclick} class={selected == ramanSpectroscopy ? 'selected' : ''}>Raman spectroscopy</button>
{:else if form}
<Overlay {overlayClosed}>
	<RamanSpectroscopyForm {experiment} onSave={ramanSpectroscopySaved} />
</Overlay>
{:else}
<button onclick={() => form = true}>Add Raman Spectroscopy Data</button>
{/if}