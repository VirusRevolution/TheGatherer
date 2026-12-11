<script>
	import UserSelector from './autocomplete/UserSelector.svelte';

	let { batch_id, aliquot_id, onSave } = $props();
	let data = $state({
		general : {
			id: '',
			name: '',
			description: '',
			responsible_person: ''
		}
	});
	let error = $state('');
	let saving = $state(false);

	function commit(user) {
		data.general.responsible_person = user.id;
	}

	async function onsubmit(ev) {
		ev.preventDefault();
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
	<input bind:value={data.general.id} required />

	<label>Name</label>
	<input bind:value={data.general.name} required />

	<label>Description</label>
	<textarea bind:value={data.general.description}></textarea>

	<label>Responsible person</label>
	<UserSelector {commit} />

	<h3>Sample Information</h3>
<!-- TODO -->
	<h3>Sequencing Strategy</h3>
	<span />
	<button type="submit" disabled={saving || !data.responsible_person}>{saving ? 'Saving…' : 'Save sequencing record'}</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}
