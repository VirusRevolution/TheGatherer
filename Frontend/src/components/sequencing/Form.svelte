<script>
	import { formDraft } from '../../lib/formDraft.svelte.js';
	import { post, put } from '../../lib/api.svelte';

	let { experiment, existing = null, onSave } = $props();

	let data = $state(existing ? $state.snapshot(existing) : {
	    experiment: experiment.id,
		preparation : {
			extraction_method : '',
			library_preparation : ''
		},
		strategy : {
		}
	});
	let error = $state('');

	function commit(user) {
		data.general.responsible_person = user.id;
	}

	const draft = formDraft(existing ? ['edit-sequencing', experiment.id] : ['sequencing', experiment.batch, experiment.id]);

	async function onsubmit(ev) {
		ev.preventDefault();
		error = '';
		try {
			const resp = existing ? await put(`sequencing/${encodeURIComponent(experiment.id)}`, data) : await post('sequencing', data);
			if (!resp.ok) throw new Error(`Could not save sequencing data (${resp.status}).`);
			const sequencing = existing ? data : await resp.json();
			await draft.clear();
			onSave(sequencing);
		} catch (cause) {
			error = cause.message;
		}
	}
</script>

<style>
	h3{
		grid-column-end: span 2;
	}
	form{
		display: grid;
		grid-template-columns: 1fr 1fr;
	}
	label{
		display: block;
	}
</style>

<h2>{existing ? 'Edit sequencing data' : 'Add sequencing Record'}</h2>
<p>{experiment.id}: {experiment.title}</p>
<p>{experiment.description}</p>

<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	<h3>Sample Preparation</h3>
	<label>Extraction Method</label>
	<input type="text" bind:value={data.preparation.extraction_method} />

	<label>Library Preparation</label>
	<input type="text" bind:value={data.preparation.library_preparation} />

	<h3>Sequencing Strategy</h3>
	<label>Sequencer</label>
	<input type="text" bind:value={data.strategy.sequencer} />

	<label>Notes</label>
	<textarea bind:value={data.strategy.notes} />

	<label>R1</label>
	<input type="number" step="0.0000001" bind:value={data.strategy.r1} >

	<label>R2</label>
	<input type="number" step="0.0000001" bind:value={data.strategy.r2} >

	<label>I1</label>
	<input type="number" step="0.0000001" bind:value={data.strategy.i1} >

	<label>I2</label>
	<input type="number" step="0.0000001" bind:value={data.strategy.i2} >
	<span />
	<button type="submit" disabled={draft.busy}>Save sequencing record</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}
