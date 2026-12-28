# Changed files

Generated 28 December 2026 by comparing `original/recovered/ExportedProject/Assets` with `port/Assets`. It is a snapshot; git history covers later changes. Paths are relative to `port/Assets/`.

Most script changes only replace old Unity calls. Unity also rewrote 640 `.meta` files on import, which are not listed. To see one change:

```bash
diff original/recovered/ExportedProject/Assets/PATH port/Assets/PATH
```

## Changed (304)

- `AnimationClip/`: `PROP_Balloon_Rising_ANIM.anim`
- `Furby/Scenes/Screens/Neighbourhood/`: `NeighbourhoodScene_Promo.unity`
- `Furby/Scenes/Utilities/`: `Firehose_original.unity`
- `Furby/Scenes/`: `Main.unity`
- `Furby/Scenes/Screens/Dashboard/TitlePage/`: `TitlePage.unity`
- `GameObject/`: `FabricAudio.prefab`, `Vocal_Playroom.prefab`
- `Mesh/`: `CH_furbyBaby_beakLw_GEO.asset`, `CH_furbyBaby_beakLw_GEO_0.asset`, `CH_furbyBaby_beakUp_GEO.asset`, `CH_furbyBaby_beakUp_GEO_0.asset`, `CH_furbyBaby_tail_GEO.asset`, `CH_furbyBaby_tongue_GEO.asset`, `CH_furbyBaby_tongue_GEO_0.asset`, `ENV_sickBay_crystalCase_lid_GEO.asset`, `FurblingEgg_whole_GEO.asset`, `FurblingEgg_whole_GEO_0.asset`, `FurblingEgg_whole_GEO_1.asset`, `FurblingEgg_whole_GEO_2.asset`, `FurblingEgg_whole_GEO_3.asset`, `FurbyWood_Eyelid_GEO.asset`, `PROP_blender_fillLiquid_GEO.asset`, `PROP_blender_fill_GEO.asset`, `VFX_Hose_WaterJet_Mesh.asset`, `VFX_Hose_WaterPuddle_Mesh.asset`, `furbyBaby_Facia_GEO_0.asset`, `furbyBaby_Feet_GEO_0.asset`, `furbyBaby_body_fins_GEO_fixedFace_0.asset`, `furbyBaby_body_main_GEO_fixedFace_0.asset`, `furbyBaby_body_occluder_GEO_fixedFace_0.asset`, `furbyBaby_eyeL_GEO.asset`, `furbyBaby_eyeL_GEO_0.asset`, `furbyBaby_eyeLidL_GEO.asset`, `furbyBaby_eyeLidL_GEO_0.asset`, `furbyBaby_eyeLidR_GEO.asset`, `furbyBaby_eyeLidR_GEO_0.asset`, `furbyBaby_eyeR_GEO.asset`, `furbyBaby_eyeR_GEO_0.asset`, `furbyBaby_facia_GEO.asset`
- `Plugins/`: `Fabric.Core.dll`, `PlayMaker.dll`
- `Plugins/Assembly-CSharp-firstpass/`: `MouseGestures.cs`, `MousePinchGestureRecognizer.cs`, `TouchScreenGestures.cs`, `UnityUtil.cs`
- `Plugins/Assembly-CSharp-firstpass/Unibill/Impl/`: `BillerFactory.cs`, `RawBillingPlatformProvider.cs`, `RemoteConfigManager.cs`, `UnibillConfiguration.cs`
- `Resources/seasonal/`: `THM_season_CNY_hood.prefab`
- `Resources/shaders/`: `Unlit - Masked Colored.shader`, `Unlit - Transparent Colored (AlphaClip).shader`, `Unlit - Transparent Colored (HardClip).shader`, `Unlit - Transparent Colored (Packed) (AlphaClip).shader`, `Unlit - Transparent Colored (Packed) (HardClip).shader`, `Unlit - Transparent Colored (Packed) (SoftClip).shader`, `Unlit - Transparent Colored (Packed).shader`, `Unlit - Transparent Colored (SoftClip).shader`, `Unlit - Transparent Colored FONT (SoftClip).shader`
- `Scripts/Assembly-CSharp/`: `CFX_AutoDestructShuriken.cs`, `CFX_Demo.cs`, `CFX_LightIntensityFade.cs`, `CameraScaler.cs`, `DragDropItem.cs`, `EyeFocalPoint.cs`, `FurMailDashboardLogic.cs`, `GetMaterial.cs`, `GetMaterialTexture.cs`, `IncubatorClockHandler.cs`, `InvEquipment.cs`, `NGUIMath.cs`, `NGUITools.cs`, `ObjectLabel.cs`, `PanWithMouse.cs`, `PlatformSpecifics.cs`, `Platforms.cs`, `QRCodeDemo.cs`, `RandomAnimationSpeed.cs`, `RsQrCodeDecode_UnitTests.cs`, `SetHueFromColour.cs`, `SheepController.cs`, `Spin.cs`, `SplineAnimatorCustomValue.cs`, `SplineGravitySimulator.cs`, `TBComponent.cs`, `TBDragOrbit.cs`, `TBPinchZoom.cs`, `TriggerEffects.cs`, `TweenColor.cs`, `TweenFOV.cs`, `TweenVolume.cs`, `UIAnchor.cs`, `UIButton.cs`, `UIButtonColor.cs`, `UICamera.cs`, `UICursor.cs`, `UIDraggableCamera.cs`, `UIOrthoCamera.cs`, `UIPanel.cs`, `UIScrollBar.cs`, `UISlider.cs`, `UIStretch.cs`, `UITextList.cs`, `UITooltip.cs`, `UIViewport.cs`, `iTween.cs`, `tk2dBaseSprite.cs`, `tk2dButton.cs`, `tk2dCamera.cs`, `tk2dPixelPerfectHelper.cs`, `tk2dSlicedSprite.cs`, `tk2dSprite.cs`, `tk2dStaticSpriteBatcher.cs`, `tk2dTextMesh.cs`
- `Scripts/Assembly-CSharp/Fabric/`: `ResourcesAudioComponent.cs`
- `Scripts/Assembly-CSharp/Furby/`: `AndroidDisplayFixer.cs`, `AndroidObbDownloader.cs`, `AnimThumbGrabber.cs`, `AnimateToCorrectOrientation.cs`, `BabyEndMinigameFlow.cs`, `BabyGoalyController.cs`, `BabyInstance.cs`, `BounceItem.cs`, `ComAirExtensions.cs`, `EggHuntFlow.cs`, `FriendsBookTutorialBoxConnector.cs`, `FurballController.cs`, `FurblingThumbPrefab.cs`, `FurbyEyeUvAnimator.cs`, `FurbyGUISection.cs`, `FurbyModeBouncerController.cs`, `FurbyStrikerController.cs`, `GenerateScratchPanel.cs`, `LevelDisplay.cs`, `LevelUpDisplay.cs`, `PlayroomSongAnims.cs`, `SlangSendUnconfirmed.cs`, `ThumbGrabber.cs`, `TutorialInstructionBox.cs`
- `Scripts/Assembly-CSharp/Furby/Incubator/`: `IncubatorGameFlow.cs`, `ManualImprintParticles.cs`
- `Scripts/Assembly-CSharp/Furby/MiniGames/HideAndSeek/`: `Generate3DHideObjects.cs`, `HideAndSeekGameFlow.cs`, `HideFurby.cs`
- `Scripts/Assembly-CSharp/Furby/MiniGames/Singalong/`: `DiscoRailAnimations.cs`, `FurblingMusicGameAnimation.cs`, `MusicGameSongPlayer.cs`, `NotesMover.cs`
- `Scripts/Assembly-CSharp/Furby/Neighbourhood/`: `RemovalVanController.cs`
- `Scripts/Assembly-CSharp/Furby/Playroom/`: `LowStatusDirty_Controller.cs`, `LowStatusHungry_Controller.cs`, `LowStatusSad_Controller.cs`, `PlayroomInteractionMediator.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/Bath/`: `BathContents.cs`, `DragItem.cs`, `DropTarget.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/Blender/`: `Blender.cs`, `BlenderHints.cs`, `FurbyBabyReanimator.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/EggCarton/`: `CartonEggGrid.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/Help/`: `HelpPanel.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/Hose/`: `DroppedItem.cs`, `FurbyHoseReactions.cs`, `Puddle.cs`, `Spray.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/PoopStation/`: `Bowl.cs`, `PoopStationFlow.cs`, `Smell.cs`, `Toilet.cs`, `ToiletLid.cs`, `ToiletRollParticles.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/Salon/`: `FurbyBubbles.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/Salon2/`: `Carousel.cs`, `Salon2Flow.cs`, `ShowerCurtain.cs`, `Tool.cs`
- `Scripts/Assembly-CSharp/Furby/Utilities/SickBay/`: `SickBayFlow.cs`
- `Scripts/Assembly-CSharp/HutongGames/PlayMaker/Actions/`: `AddAnimationClip.cs`, `AddExplosionForce.cs`, `AddForce.cs`, `AddMixingTransform.cs`, `AddTorque.cs`, `AnimationSettings.cs`, `AudioMute.cs`, `AudioPause.cs`, `AudioPlay.cs`, `AudioStop.cs`, `BlendAnimation.cs`, `Blink.cs`, `CapturePoseAsAnimationClip.cs`, `EnableAnimation.cs`, `Explosion.cs`, `FindChild.cs`, `Flicker.cs`, `GameObjectIsVisible.cs`, `GetIPhoneSettings.cs`, `GetMass.cs`, `GetSpeed.cs`, `GetVelocity.cs`, `IsKinematic.cs`, `IsSleeping.cs`, `MouseLook.cs`, `MouseLook2.cs`, `PlayAnimation.cs`, `PlayRandomAnimation.cs`, `Raycast.cs`, `RemoveMixingTransform.cs`, `RewindAnimation.cs`, `SetAnimationSpeed.cs`, `SetAnimationTime.cs`, `SetAnimationWeight.cs`, `SetAudioClip.cs`, `SetAudioLoop.cs`, `SetAudioPitch.cs`, `SetAudioVolume.cs`, `SetBackgroundColor.cs`, `SetCameraCullingMask.cs`, `SetCameraFOV.cs`, `SetHandsPosition.cs`, `SetIsKinematic.cs`, `SetJointConnectedBody.cs`, `SetLightColor.cs`, `SetLightCookie.cs`, `SetLightFlare.cs`, `SetLightIntensity.cs`, `SetLightRange.cs`, `SetLightSpotAngle.cs`, `SetLightType.cs`, `SetMass.cs`, `SetMaterial.cs`, `SetMaterialColor.cs`, `SetMaterialFloat.cs`, `SetMaterialTexture.cs`, `SetRandomMaterial.cs`, `SetShadowStrength.cs`, `SetTextureOffset.cs`, `SetTextureScale.cs`, `SetVelocity.cs`, `SetVisibility.cs`, `Sleep.cs`, `StopAnimation.cs`, `TakeScreenshot.cs`, `UseGravity.cs`, `WakeUp.cs`, `iTweenFsmAction.cs`
- `Scripts/Assembly-CSharp/MMT/`: `MobileMovieTexture.cs`
- `Scripts/Assembly-CSharp/Relentless/`: `AnimEventReaction.cs`, `AssetBundleHelpers.cs`, `CameraController.cs`, `CameraControllerDragToPan.cs`, `CameraSizeLimits.cs`, `ContinueAnimation.cs`, `DeviceRegister.cs`, `DeviceSettings.cs`, `DraggableCamera.cs`, `GameEventConsumer.cs`, `GuiTextureFullscreen.cs`, `IOSProperties.cs`, `IPhoneResolutionMatrix.cs`, `InputInactivity.cs`, `LocalisationHelper.cs`, `LookAtTouch.cs`, `ModelInstance.cs`, `NetworkHelper.cs`, `PrefabGroupLayoutAsset.cs`, `ReturnToPoolAfterAnimation.cs`, `SetupNetworking.cs`, `SimplePlayerPrefsDataModel.cs`, `Texture2DExtensions.cs`, `WaitForAnimationToFinish.cs`
- `Scripts/Assembly-CSharp/Relentless/Network/HTTP/`: `WWWHttpRequest.cs`
- `Scripts/Assembly-CSharp/tk2dRuntime/TileMap/`: `RenderMeshBuilder.cs`
- `Scripts/Assembly-UnityScript/`: `AnimatedMaterial.cs`
- `Shader/`: `AdditiveVertexColor.shader`, `Alpha-Diffuse.shader`, `BRDFAtlasCubeMapSpec.shader`, `BlenderFillShader.shader`, `Furby Eyes.shader`, `HoseShader.shader`, `IncubatorIce.shader`, `Normal-Glossy.shader`, `Particle Add Always On Top.shader`, `Particle Add.shader`, `Particle AddSmooth.shader`, `Particle Alpha Blend.shader`, `Particle Premultiply Blend.shader`, `RS Mobile - Diffuse Texture Alpha.shader`, `RS Mobile - Diffuse Texture Opaque.shader`, `RS Mobile - FurFins Texture.shader`, `RS Mobile - FurMain Texture.shader`, `RS Mobile - FurOccluder.shader`, `RS Mobile - Metal Texture Opaque.shader`, `RS Mobile - Specular Texture Alpha Forward 10.shader`, `RS Mobile - Specular Texture Alpha.shader`, `RS Mobile - Specular Texture Opaque Rim.shader`, `RS Mobile - Specular Texture Opaque.shader`, `RS Mobile - Unlit Texture Alpha.shader`, `RS Mobile - Unlit VertexColour Texture Opaque.shader`, `Reflect-Diffuse.shader`, `Reflect-Glossy.shader`, `Reflect-VertexLit.shader`, `Unlit-Alpha.shader`, `Unlit-Normal.shader`, `YCrCbtoRGB.shader`

## Added (18)

- `./`: `Editor`, `OldBundles`
- `Mesh/`: `Unbatched`
- `Plugins/`: `LegacyUnity.dll`, `iOS`
- `Plugins/Assembly-CSharp-firstpass/`: `FurbyTest.cs`
- `Plugins/Assembly-CSharp-firstpass/Unibill/Impl/`: `FurbyFreeStore.cs`
- `Resources/`: `OldBundles`, `OldVideos`
- `Scripts/Assembly-CSharp/`: `LegacyGUIText.cs`, `LegacyGUITexture.cs`
- `Scripts/Assembly-CSharp/Relentless/`: `OldBundle.cs`
- `Shader/`: `Alpha-BumpSpec.shader`, `Alpha-Glossy.shader`, `BRDFAtlasAnisoSpec.shader`, `BRDFAtlasSpec.shader`, `RS Mobile - Specular VertexColour Texture Opaque.shader`, `RS Mobile - Unlit Texture Opaque.shader`

## Removed (58)

- `Scripts/Assembly-CSharp/HutongGames/PlayMaker/Actions/`: `AddComponent.cs`, `AddScript.cs`, `CreateObject.cs`, `GUIElementHitTest.cs`, `GetLocationInfo.cs`, `MasterServerClearHostList.cs`, `MasterServerGetHostCount.cs`, `MasterServerGetHostData.cs`, `MasterServerGetNextHostData.cs`, `MasterServerGetProperties.cs`, `MasterServerRegisterHost.cs`, `MasterServerRequestHostList.cs`, `MasterServerSetProperties.cs`, `MasterServerUnregisterHost.cs`, `NetworkCloseConnection.cs`, `NetworkConnect.cs`, `NetworkDestroy.cs`, `NetworkDisconnect.cs`, `NetworkGetConnectedPlayerProperties.cs`, `NetworkGetConnectionsCount.cs`, `NetworkGetIsMessageQueueRunning.cs`, `NetworkGetLastPing.cs`, `NetworkGetLocalPlayerProperties.cs`, `NetworkGetMaximumConnections.cs`, `NetworkGetMessagePlayerProperties.cs`, `NetworkGetMinimumAllocatableViewIDs.cs`, `NetworkGetNetworkDisconnectionInfos.cs`, `NetworkGetNextConnectedPlayerProperties.cs`, `NetworkGetOnFailedToConnectProperties.cs`, `NetworkGetPlayerPing.cs`, `NetworkGetSendRate.cs`, `NetworkGetTime.cs`, `NetworkHavePublicIpAddress.cs`, `NetworkInitializeServer.cs`, `NetworkInstantiate.cs`, `NetworkIsClient.cs`, `NetworkIsServer.cs`, `NetworkPeerTypeSwitch.cs`, `NetworkSetIsMessageQueueRunning.cs`, `NetworkSetLevelPrefix.cs`, `NetworkSetLogLevel.cs`, `NetworkSetMaximumConnections.cs`, `NetworkSetMinimumAllocatableViewIDs.cs`, `NetworkSetSendRate.cs`, `NetworkViewIsMine.cs`, `NetworkViewRemoveRPCs.cs`, `SendRemoteEvent.cs`, `SetGUIText.cs`, `SetGUITexture.cs`, `SetGUITextureAlpha.cs`, `SetGUITextureColor.cs`, `StartLocationServiceUpdates.cs`, `StartServer.cs`, `StopLocationServiceUpdates.cs`, `TouchGUIEvent.cs`
- `Scripts/Assembly-UnityScript/Properties/`: `AssemblyInfo.cs`
- `StreamingAssets/`: `Generated`, `Video`
