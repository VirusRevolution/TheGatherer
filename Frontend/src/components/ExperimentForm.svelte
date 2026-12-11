<script>
    import { post } from '../lib/api.svelte';

    import UserSelector from './autocomplete/UserSelector.svelte';

    let { aliquot, onSave = defaultOnSave } = $props();

    let data = $state({
        id: '',
        batch: aliquot.batch,
        title: '',
        description: '',
        responsible_person: '',
        aliquots : [ aliquot.id ]
    });
    let disabled = false; // TODO
    let error = $state('');
    let saving = $state(false);

    function commit(user) {
        data.responsible_person = user.id;
    }

    function defaultOnSave(experiment){
		console.log('saved',experiment);
	}

    async function onsubmit(ev) {
        ev.preventDefault();
        const resp = await post(`batch/${aliquot.batch}/experiments`,data);
        if (resp.ok) onSave(await resp.json());
        // TODO
    }
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
    }
    label{
        display: block;
    }
</style>

<h2>Add Experiment</h2>
<form {onsubmit}>
	<label>Batch</label>
	<span>{aliquot.batch}</span>

    <label>Aliquot</label>
    <span>{aliquot.id}</span>

    <label>ID</label>
    <input type="text" bind:value={data.id} required/>

    <label>Title</label>
    <input type="text" bind:value={data.title} required/>

    <label>Description</label>
    <textarea bind:value={data.description}></textarea>

    <label>Responsible person</label>
    <UserSelector {commit}/>

    <span/>
    <button type="submit" {disabled}>{saving ? 'Saving…' : 'Save sequencing record'}</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}

<!--
<pre>
	<code>
		{JSON.stringify(aliquot, null, 2)}
	</code>
</pre>
-->