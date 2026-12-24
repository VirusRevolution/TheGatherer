<script>
	import { formDraft } from '../../lib/formDraft.svelte.js';
	import BatchForm from './BatchForm.svelte'
	import Overlay   from '../Overlay.svelte';

	import { get, post, put } from '../../lib/api.svelte';

	let { experiment, sample = null, onSave = defaultOnSave } = $props();

	const fields = [ 'sample_code', 'virus_name', 'virus_strain', 'virus_species', 'virus_genus', 'virus_family', 'virus_order', 'host_name', 'propagation_type', 'propagation_substrate', 'propagation_incubation', 'propagation_expected_effect', 'providing_institution', 'providing_date', 'reference_doi', 'notes'];
	let batch_details = $state(null);
	let loading = $state(true);
	let error = $state('');

	let new_sample = $state(sample ? $state.snapshot(sample) : {
		id : 0,
		experiment_id: experiment.id,
	    sample_code : null,
	    virus:{
	        name : null,
	        strain : null,
	        species : null,
	        genus : null,
	        family : null,
	        order : null
	    },
	    host_name : null,
	    propagation : {
	        type : null,
	        substrate : null,
	        incubation : null,
	        expected_effect : null
	    },
	    providing_institution : null,
	    providing_date : null,
	    reference_doi : null,
	    notes : null
	});

	function batchDetailsSaved(batchDetails){
		batch_details = batchDetails;
	}

	function defaultOnSave(sample){
		console.log('defaultOnSave(…)',{sample})
	}

	async function loadBatchData(){
		if (experiment && !sample){
			loading = true;
			const resp = await get(`infection/batch/${experiment.batch}`);
			if (resp.ok) batch_details = await resp.json();
			loading = false;
		}
	}

	const draft = formDraft(sample ? ['edit-infection-sample', experiment.id, sample.id] : ['infection-sample', experiment.batch, experiment.id]);

	async function onsubmit(ev){
		ev.stopPropagation();
		ev.preventDefault();
		error = '';
		const endpoint = `infection/experiment/${encodeURIComponent(experiment.id)}`;
		try {
			const resp = sample ? await put(`${endpoint}/sample/${sample.id}`, new_sample) : await post(endpoint, new_sample);
			if (!resp.ok) throw new Error(`Could not save infection sample (${resp.status}).`);
			const saved = await resp.json();
			await draft.clear();
			onSave(saved);
		} catch (cause) {
			error = cause.message;
		}
	}

	$effect(loadBatchData);
</script>

<style>
	form{
		display: grid;
		grid-template-columns: 1fr 1fr;
	}
	label{
		display: block;
	}
	h2, textarea{
		grid-column-end: span 2;
	}
</style>

{#if loading && !sample}
Checking infection details…
{:else if batch_details || sample}
<h1>{sample ? 'Edit infection sample' : 'Add new infection sample'}</h1>
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	<label>Technique</label>
	<span>{experiment.id}: {experiment.title}</span>

	<label>Sample code</label>
	<input type="text" bind:value={new_sample.sample_code} />

	<h2>Virus</h2>
	<label>Name</label>
	<input type="text" bind:value={new_sample.virus.name} />

	<label>Strain</label>
	<input type="text" bind:value={new_sample.virus.strain} />

	<label>Species</label>
	<input type="text" bind:value={new_sample.virus.species} />

	<label>Genus</label>
	<input type="text" bind:value={new_sample.virus.genus} />

	<label>Family</label>
	<input type="text" bind:value={new_sample.virus.family} />

	<label>Order</label>
	<input type="text" bind:value={new_sample.virus.order} />

	<h2>Propagation</h2>
	<label>Type</label>
	<input type="text" bind:value={new_sample.propagation.type} />

	<label>Substrate</label>
	<input type="text" bind:value={new_sample.propagation.substrate} />

	<label>Incubation</label>
	<input type="text" bind:value={new_sample.propagation.incubation} />

	<label>Expected Effect</label>
	<input type="text" bind:value={new_sample.propagation.expected_effect} />

	<label>Host name</label>
	<input type="text" bind:value={new_sample.host_name} />

	<h2>Provision</h2>
	<label>Providing Institution</label>
	<input type="text" bind:value={new_sample.providing_institution} />

	<label>Provision Date</label>
	<input type="date" value={new_sample.providing_date?.slice(0,10) ?? ''}
		oninput={ev => {
			const date = ev.currentTarget.value;
			new_sample.providing_date = date === sample?.providing_date?.slice(0,10) ? sample.providing_date : date || null;
		}} />

	<label>Reference DOI</label>
	<input type="text" bind:value={new_sample.reference_doi} />

	<label>Notes:</label>
	<textarea bind:value={new_sample.notes}></textarea>

	<span></span>
	<button type="submit" disabled={draft.busy}>Save infection sample</button>
</form>
{#if error}<p role="alert">{error}</p>{/if}
{:else}
<BatchForm batch_id={experiment.batch} onSave={batchDetailsSaved} />
{/if}
