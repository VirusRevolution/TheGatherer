<script>
    import { get } from '../lib/api.svelte';
    import UserSelector from "./autocomplete/UserSelector.svelte";
    let { button = "Save", model_name, onSave = defaultOnSave, prefill = {} } = $props();
    let fields = $state(null);
    let data = $state(prefill);

    function defaultOnSave(json){
        console.log('Form Input:', json);
    }

    function typeOf(field){
        if (field.type === 'str') return 'text';
        if (field.type === 'datetime') return 'datetime-local';
        console.warn('unknown type:', field.type, 'Please add corresponding type to function typeOf in AutoForm.svelte!');
        return 'text';
    }

    async function loadModel(){
        fields = false;
        const resp = await get(`model/${model_name}`);
        if (resp.ok) {
            let json = await resp.json();
            for (let field of json) {
                if (!data[field.name]) data[field.name] = null;
            }
            fields = json;
        }
    }

    function onsubmit(ev){
        ev.preventDefault();
        ev.stopPropagation();
        onSave(data);
    }

    $effect(loadModel);
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.2rem;
    }
    label{
        display: block;
        text-align: left;
        padding-left: 10px;
        text-transform: capitalize;
    }
</style>

{#if fields}
<form {onsubmit}>
    {#each fields as field}
    {#if field.type === 'UserId'}
    <UserSelector bind:user_id={data[field.name]}/>
    {:else}
    <input type={typeOf(field)} bind:value={data[field.name]} />
    {/if}
    <label>{field.name.replace('_', ' ')}{field.optional?'':'*'}</label>
    {/each}
    <button type="submit">{button}</button>
</form>
{/if}

<!--
<pre>
    <code>
        {JSON.stringify({fields,data}, null, 2)}
    </code>
</pre>
<!-- -->