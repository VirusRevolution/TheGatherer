<script>
	import UserSelector from '../autocomplete/UserSelector.svelte';

	import { post } from '../../lib/api.svelte';

	let { experiment, onSave } = $props();

	let data = $state({
	    experiment: experiment.id,
		preparation : {
			extraction_method : '',
			library_preparation : ''
		},
		strategy : {
		}
	});
	let disabled = false; // TODO
	let error = $state('');
	let saving = $state(false);

	function commit(user) {
		data.general.responsible_person = user.id;
	}

	async function onsubmit(ev) {
		ev.preventDefault();
		const resp = await post('sequencing',data);
		if (resp.ok) onSave(await resp.json());
		// TODO: handle errors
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

<h2>Add sequencing Record</h2>
<p>{experiment.id}: {experiment.title}</p>
<p>{experiment.description}</p>

<form {onsubmit}>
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
	<button type="submit" {disabled}>{saving ? 'Saving…' : 'Save sequencing record'}</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}
