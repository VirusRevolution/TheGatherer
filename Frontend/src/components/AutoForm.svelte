<script>
    // TODO: Extend to allow for multiple models

    import { get } from '../lib/api.svelte';
    import UserSelector from "./autocomplete/UserSelector.svelte";
    let { button = "Save", model_names, onSave = defaultOnSave, template = {}, title = null } = $props();
    let models = $state(null);
    let data = $state(template);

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
        models = false;
        if (!Array.isArray(model_names)) model_names = [ model_names ];

        for (let model_name of model_names){
            const resp = await get(`model/${model_name}`);
            if (resp.ok) {
                if (!models) models = {};
                let json = await resp.json();
                for (let field of json) {
                    if (!data[model_name]) data[model_name] = {};
                    if (!data[model_name][field.name]) data[model_name][field.name] = null;
                }
                models[model_name] = json;
            }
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
        gap: 0.5rem;
    }
    label{
        display: block;
        text-align: left;
        text-transform: capitalize;
    }
</style>

{#if title}
<h2>{title}</h2>
{/if}
{#if models}
<form {onsubmit}>
    {#each Object.entries(models) as [name, fields]}
        {#each fields.filter(f => f.form !== 'hidden') as field}
        {#if field.form === "fixed"}
        <span>{data[name][field.name]}</span>
        {:else if field.type === 'UserId' && field.name != 'id'} <!-- when field.name is id and type is UserId, we are in the user form -->
        <UserSelector bind:user_id={data[name][field.name]}/>
        {:else if field.name === 'description'}
        <textarea bind:value={data[name][field.name]} />
        {:else}
        <input type={typeOf(field)} bind:value={data[name][field.name]} />
        {/if}
        <label>{field.name.replace('_', ' ')}{field.optional||field.form=== "fixed"?'':'*'}</label>
        {/each}
    {/each}
    <button type="submit">{button}</button>
</form>
{/if}

<pre>
    <code>
        {JSON.stringify({models,data}, null, 2)}
    </code>
</pre>
<!-- -->