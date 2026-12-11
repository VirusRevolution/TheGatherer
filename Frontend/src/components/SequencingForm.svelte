<script>
	import { post } from '../lib/api.svelte';

	import UserSelector from './autocomplete/UserSelector.svelte';

	let { batch_id, aliquot_id, onSave } = $props();
	let data = $state({
		general : {
			id: '',
			title: '',
			description: '',
			responsible_person: ''
		},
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
		if (resp.ok){
			const experiment = await resp.json();
		}
		// TODO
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

<h2>Add sequencing record</h2>
<form {onsubmit}>
	<h3>General Information</h3>
	<label>Experiment ID</label>
	<input type="text" bind:value={data.general.id} required />

	<label>Title</label>
	<input type="text" bind:value={data.general.title} required />

	<label>Description</label>
	<textarea bind:value={data.general.description}></textarea>

	<label>Responsible person</label>
	<UserSelector {commit} />

	<h3>Sample Preparation</h3>
	<label>Extraction Method</label>
	<input type="text" bind:value={data.preparation.extraction_method} />

	<label>Library Preparation</label>
	<input type="text" bind:value={data.preparation.library_repraration} />

	<h3>Sequencing Strategy</h3>
	<label>Sequencer</label>
	<input type="text" bind:value={data.strategy.sequencer} />

	<label>Notes</label>
	<textarea bind:value={data.strategy.notes} />

	<label>R1</label>
	<input type="number" bind:value={data.strategy.r1} >

	<label>R2</label>
	<input type="number" bind:value={data.strategy.r2} >

	<label>I1</label>
	<input type="number" bind:value={data.strategy.i1} >

	<label>I2</label>
	<input type="number" bind:value={data.strategy.i2} >
	<span />
	<button type="submit" {disabled}>{saving ? 'Saving…' : 'Save sequencing record'}</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}
