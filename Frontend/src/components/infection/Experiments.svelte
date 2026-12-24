<script>
	import { onMount } from 'svelte';
	import { get }     from '../../lib/api.svelte';

	import ExperimentForm from './ExperimentForm.svelte';
	import Overlay        from '../Overlay.svelte';

	let { displaySample = defaultDisplay, experiment, canEdit, selected = $bindable() } = $props();
	let samples = $state([]);
	let form    = $state(false);
	let editSample = $state(null);
	let selectedSample = $derived(samples.includes(selected) ? selected : samples.length === 1 ? samples[0] : null);

	function defaultDisplay(sample){
		console.log('displaySample(…)',sample);
	}

	function overlayClosed(){
		form = false;
		editSample = null;
	}

	function select(sample){
		selected = sample;
		displaySample(sample);
	}

	function sampleSaved(sample){
		if (editSample) Object.assign(editSample, sample);
		else samples.push(sample);
		overlayClosed();
	}

	async function loadSamples(){
		if (experiment){
			const resp = await get(`infection/experiment/${experiment.id}`);
			if (resp.ok) samples = await resp.json();
		}
	}

	onMount(loadSamples);
</script>

<tr>
    <th scope="row">Infection experiment</th>
    <td>
        <button disabled={!canEdit} onclick={() => form = true}>Add Infection Data</button>
    </td>
    <td>
        <button disabled={!canEdit || !selectedSample} onclick={() => editSample = selectedSample}>Edit Infection Data</button>
        {#if form || editSample}
        <Overlay {overlayClosed} fixed>
            <ExperimentForm {experiment} sample={editSample} onSave={sampleSaved} />
        </Overlay>
        {/if}
    </td>
    <td class="row-records">
        {#each samples as sample (sample.id)}
        <button class:selected={selected === sample} onclick={() => select(sample)}>
            Infection sample: {sample.sample_code} {sample.virus.name}
        </button>
        {/each}
    </td>
</tr>
